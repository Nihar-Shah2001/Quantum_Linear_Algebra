"""Tests of the adjoint of a block encoding."""

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st
from qiskit import QuantumCircuit
from qiskit.circuit.random import random_circuit
from qiskit.exceptions import QiskitError

import qla

from .helpers import banded, circuit_matrix, encoded_matrix


@given(
    num_qubits=st.integers(1, 4),
    ancillas=st.integers(0, 4),
    phase=st.floats(-np.pi, np.pi),
    seed=st.integers(0, 2**32 - 1),
)
def test_adjoint_encodes_the_conjugate_transpose(
    num_qubits: int, ancillas: int, phase: float, seed: int
) -> None:
    """Any block of any unitary is conjugate-transposed, including its phase."""
    circuit = random_circuit(num_qubits, 3, seed=seed)
    circuit.global_phase += phase
    encoding = qla.BlockEncoding(circuit, 2.0, min(ancillas, num_qubits), 0.1)
    result = qla.adjoint(encoding)
    assert (result.alpha, result.ancillas, result.error) == (
        encoding.alpha,
        encoding.ancillas,
        encoding.error,
    )
    np.testing.assert_allclose(
        encoded_matrix(result), encoded_matrix(encoding).conj().T, atol=1e-10
    )


@pytest.mark.parametrize("is_tridiag", [False, True])
def test_adjoint_swaps_the_off_diagonals(*, is_tridiag: bool) -> None:
    """The transpose of a banded matrix exchanges its sub- and super-diagonal."""
    encoding = qla.banded_circulant(
        3, np.array([0.3, 0.5, -0.2]), is_tridiag=is_tridiag
    )
    expected = banded(np.array([-0.2, 0.5, 0.3]), 3, periodic=not is_tridiag)
    np.testing.assert_allclose(
        encoded_matrix(qla.adjoint(encoding)), expected, atol=1e-7
    )


def test_adjoint_works_on_the_results_of_other_operations() -> None:
    """Sums, products and adjoints can be inverted, and used in further operations."""
    a = qla.banded_circulant(1, np.array([0.3, 0.5, 0.2]))
    b = qla.banded_circulant(1, np.array([0.1, 0.4, 0.6]), is_tridiag=True)
    total = qla.lcu([a, b], np.array([0.5, -2j]))
    product = qla.mat_mul(a, b)
    for encoding in (total, product, qla.adjoint(total)):
        np.testing.assert_allclose(
            encoded_matrix(qla.adjoint(encoding)),
            encoded_matrix(encoding).conj().T,
            atol=1e-7,
        )

    hermitian_part = qla.lcu([b, qla.adjoint(b)], np.array([0.5, 0.5]))
    matrix = encoded_matrix(b)
    np.testing.assert_allclose(
        encoded_matrix(hermitian_part), (matrix + matrix.conj().T) / 2, atol=1e-7
    )


def test_adjoint_keeps_registers_and_leaves_its_input_unchanged() -> None:
    """The result has the same named registers as the input, which is not modified."""
    circuit = QuantumCircuit(2, global_phase=0.3)
    circuit.barrier()
    circuit.s(1)
    encoding = qla.BlockEncoding(circuit.copy(), 1.0, 1, 0.0)
    result = qla.adjoint(encoding)
    assert result.circuit.qregs == circuit.qregs
    assert encoding.circuit == circuit
    np.testing.assert_allclose(
        circuit_matrix(result.circuit), circuit_matrix(circuit).conj().T, atol=1e-12
    )


def test_adjoint_scales_to_matrices_too_large_to_write_down() -> None:
    """The circuit is inverted gate by gate, not as a dense matrix."""
    encoding = qla.banded_circulant(20, np.array([0.3, 0.5, 0.2]))
    assert qla.adjoint(encoding).circuit.num_qubits == encoding.circuit.num_qubits


def test_adjoint_rejects_invalid_inputs() -> None:
    """The input must be a block encoding with a unitary circuit."""
    with pytest.raises(TypeError, match="must be a BlockEncoding"):
        qla.adjoint(QuantumCircuit(1))
    measured = QuantumCircuit(1, 1)
    measured.measure(0, 0)
    with pytest.raises(QiskitError):
        qla.adjoint(qla.unitary(measured))
