"""Tests of the linear combination of unitaries."""

import numpy as np
import numpy.typing as npt
import pytest
from hypothesis import example, given
from hypothesis import strategies as st
from qiskit import QuantumCircuit
from qiskit.circuit import AnnotatedOperation, ControlModifier
from qiskit.circuit.library import XGate
from qiskit.circuit.random import random_circuit
from qiskit.exceptions import QiskitError

import qla

from .helpers import banded, circuit_matrix, encoded_matrix


def pauli(name: str) -> qla.BlockEncoding:
    """Return a one-qubit Pauli gate as a block encoding."""
    circuit = QuantumCircuit(1)
    getattr(circuit, name)(0)
    return qla.unitary(circuit)


@given(
    coefficients=st.lists(
        st.complex_numbers(min_magnitude=1e-3, max_magnitude=10),
        min_size=1,
        max_size=5,
    ),
    seed=st.integers(0, 2**32 - 1),
)
# Regressions: converting terms to dense matrices lost precision on the first of these
# and crashed on the second.
@example(coefficients=[1j, 1 + 2**-14, 1j], seed=231)
@example(coefficients=[1, 1], seed=200404)
def test_lcu_encodes_any_complex_combination(
    coefficients: list[complex], seed: int
) -> None:
    """The encoded block is the weighted sum, for any phases and number of terms."""
    circuits = [random_circuit(2, 2, seed=seed + i) for i in range(len(coefficients))]
    encoding = qla.lcu([qla.unitary(c) for c in circuits], np.array(coefficients))

    expected = sum(
        c * circuit_matrix(u) for c, u in zip(coefficients, circuits, strict=True)
    )
    np.testing.assert_allclose(encoded_matrix(encoding), expected, atol=1e-10)
    assert encoding.alpha == pytest.approx(np.abs(coefficients).sum())
    assert encoding.ancillas == (len(coefficients) - 1).bit_length()


@pytest.mark.parametrize("coefficients", [[0.5, -0.5], [0.5, 0.5j], [-1, -1j]])
def test_lcu_respects_sign_and_phase(coefficients: list[complex]) -> None:
    """Regression: negative and complex coefficients used to lose their phase."""
    encoding = qla.lcu([pauli("x"), pauli("z")], np.array(coefficients))
    c_x, c_z = coefficients
    np.testing.assert_allclose(
        encoded_matrix(encoding), [[c_z, c_x], [c_x, -c_z]], atol=1e-10
    )


def test_lcu_scales_alpha_by_the_alpha_of_its_inputs() -> None:
    """Regression: the alpha of the inputs used to be ignored."""
    arrs = [np.array([0.3, 0.5, 0.2]), np.array([0.1, 0.4, 0.6])]
    encodings = [qla.banded_circulant(2, arr) for arr in arrs]
    encoding = qla.lcu(encodings, np.array([0.4, -0.6]))
    assert encoding.alpha == pytest.approx(4.0)
    assert encoding.ancillas == 1 + encodings[0].ancillas
    np.testing.assert_allclose(
        encoded_matrix(encoding),
        banded(0.4 * arrs[0] - 0.6 * arrs[1], 2, periodic=True),
        atol=1e-9,
    )


@pytest.mark.parametrize("coefficient", [1.0, 2.5, -0.5, 1j])
def test_lcu_accepts_a_single_term(coefficient: complex) -> None:
    """Regression: one term used to crash in state preparation."""
    encoding = qla.lcu([pauli("x")], np.array([coefficient]))
    assert encoding.ancillas == 0
    np.testing.assert_allclose(
        encoded_matrix(encoding), [[0, coefficient], [coefficient, 0]], atol=1e-10
    )


def test_lcu_error_bounds_the_true_error() -> None:
    """Errors add up weighted by |c|; here the bound is attained."""
    alpha, error = 2.0, 0.1
    rotated = QuantumCircuit(1, global_phase=2 * np.arcsin(error / (2 * alpha)))
    approximate = qla.BlockEncoding(rotated, alpha, 0, error)
    coefficients = np.array([0.5, 1.5])
    encoding = qla.lcu([approximate, approximate], coefficients)
    target = coefficients.sum() * alpha * np.eye(2)
    actual = np.linalg.norm(encoded_matrix(encoding) - target, ord=2)
    assert encoding.error == pytest.approx(coefficients.sum() * error)
    assert actual == pytest.approx(encoding.error)


@pytest.mark.parametrize(
    ("coefficients", "message"),
    [
        (np.array([1.0]), "must match"),
        (np.array([[1.0], [1.0]]), "1D"),
        (np.array(["a", "b"]), "numeric"),
        (np.array([1.0, np.nan]), "finite"),
        (np.array([0.0, 0.0]), "cannot all be zero"),
    ],
)
def test_lcu_rejects_bad_coefficients(
    coefficients: npt.NDArray[np.float64], message: str
) -> None:
    """Malformed coefficient arrays are reported clearly."""
    with pytest.raises(ValueError, match=message):
        qla.lcu([pauli("x"), pauli("z")], coefficients)


def test_lcu_rejects_wrong_types() -> None:
    """Each argument must have the documented type."""
    ones = np.ones(2)
    x = pauli("x")
    with pytest.raises(TypeError, match="`coefficients` must be a NumPy array"):
        qla.lcu([x, x], [1.0, 1.0])  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="`unitaries` must be a list"):
        qla.lcu((x, x), ones)  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="index 1 is not a BlockEncoding"):
        qla.lcu([x, QuantumCircuit(1)], ones)


def test_lcu_rejects_an_empty_sum() -> None:
    """There must be something to add."""
    with pytest.raises(ValueError, match="at least one"):
        qla.lcu([], np.array([]))


@pytest.mark.parametrize(
    ("other", "message"),
    [
        (qla.BlockEncoding(QuantumCircuit(3), 1.0, 1, 0.0), "number of qubits"),
        (qla.BlockEncoding(QuantumCircuit(2), 1.0, 0, 0.0), "number of ancillas"),
        (qla.BlockEncoding(QuantumCircuit(2), 2.0, 1, 0.0), "alpha"),
        (qla.BlockEncoding(QuantumCircuit(2), 1.0, 1, 0.1), "error"),
    ],
)
def test_lcu_rejects_incompatible_encodings(
    other: qla.BlockEncoding, message: str
) -> None:
    """All terms must share size, ancillas, alpha and error."""
    reference = qla.BlockEncoding(QuantumCircuit(2), 1.0, 1, 0.0)
    with pytest.raises(ValueError, match=f"must have the same {message}"):
        qla.lcu([reference, other], np.ones(2))


def test_lcu_accepts_barriers_and_annotated_gates() -> None:
    """Terms may contain unitary operations that are not plain gates."""
    plain, annotated = QuantumCircuit(2), QuantumCircuit(2)
    plain.cx(0, 1)
    annotated.barrier()
    annotated.append(AnnotatedOperation(XGate(), ControlModifier(1)), [0, 1])
    coefficients = np.array([0.5, -2.0])
    encoding = qla.lcu([qla.unitary(plain), qla.unitary(annotated)], coefficients)
    np.testing.assert_allclose(
        encoded_matrix(encoding), -1.5 * circuit_matrix(plain), atol=1e-10
    )


def test_lcu_rejects_measurements() -> None:
    """A term that is not unitary is an error."""
    measured = QuantumCircuit(1, 1)
    measured.measure(0, 0)
    with pytest.raises(QiskitError):
        qla.lcu([qla.unitary(measured)], np.ones(1))


def test_lcu_leaves_its_inputs_unchanged() -> None:
    """The phase of a coefficient is applied to a copy of the term."""
    x = pauli("x")
    qla.lcu([x, x], np.array([1j, -1]))
    assert x == pauli("x")


def test_lcu_scales_to_matrices_too_large_to_write_down() -> None:
    """Regression: terms used to become dense matrices, 8192 rows each here."""
    encoding = qla.banded_circulant(10, np.array([0.3, 0.5, 0.2]))
    combination = qla.lcu([encoding, encoding], np.array([1.0, -0.5]))
    assert combination.circuit.num_qubits == 14
    assert combination.alpha == pytest.approx(6.0)
