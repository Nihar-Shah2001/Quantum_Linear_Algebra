"""Tests of the BlockEncoding class and its constructors."""

import dataclasses

import numpy as np
import numpy.typing as npt
import pytest
from hypothesis import given
from hypothesis import strategies as st
from qiskit import QuantumCircuit

import qla

from .helpers import banded, encoded_matrix

ARR = np.array([0.3, 0.5, 0.2])

unit_floats = st.floats(-1, 1)


@given(
    m=st.integers(1, 4),
    sub=unit_floats,
    main=st.floats(0, 2),
    sup=unit_floats,
    alpha=st.floats(0.1, 10),
    is_tridiag=st.booleans(),
)
def test_banded_circulant_encodes_the_matrix(  # noqa: PLR0913
    *, m: int, sub: float, main: float, sup: float, alpha: float, is_tridiag: bool
) -> None:
    """Any arr whose entries are in range once divided by alpha is encoded exactly."""
    arr = np.array([sub, main, sup]) * alpha * (1 - 1e-12)
    encoding = qla.banded_circulant(m, arr, alpha=alpha, is_tridiag=is_tridiag)
    assert (encoding.alpha, encoding.ancillas, encoding.error) == (4 * alpha, 3, 0)
    np.testing.assert_allclose(
        encoded_matrix(encoding),
        banded(arr, m, periodic=not is_tridiag),
        atol=1e-9 * alpha,
    )


@pytest.mark.parametrize(
    ("arr", "alpha"),
    [
        ([0.5, 0.5, 0.5], 0.1),  # in range only before dividing by alpha
        ([0.5, 3.0, 0.5], 1),  # main diagonal above 2
        ([0.5, -0.1, 0.5], 1),  # main diagonal below 0
        ([1.5, 1.0, 0.5], 1),
        ([0.5, 1.0, -1.5], 1),
    ],
)
def test_banded_circulant_rejects_out_of_range_entries(
    arr: list[float], alpha: float
) -> None:
    """Entries that have no rotation angle are an error, not a NaN circuit."""
    with pytest.raises(ValueError, match="arr / alpha must satisfy"):
        qla.banded_circulant(2, np.array(arr), alpha=alpha)


def test_banded_circulant_range_is_checked_after_scaling() -> None:
    """A large enough alpha makes large entries valid."""
    arr = np.array([2.0, 3.0, -4.0])
    encoding = qla.banded_circulant(2, arr, alpha=4)
    np.testing.assert_allclose(
        encoded_matrix(encoding), banded(arr, 2, periodic=True), atol=1e-9
    )


@pytest.mark.parametrize("alpha", [0, -1, np.nan, np.inf])
def test_banded_circulant_rejects_bad_alpha(alpha: float) -> None:
    """The scale must be a positive finite number."""
    with pytest.raises(ValueError, match="alpha must be positive and finite"):
        qla.banded_circulant(2, ARR, alpha=alpha)


@pytest.mark.parametrize(
    "arr",
    [
        np.array([0.5, 1.0]),
        np.array([0.5, 1.0, 0.5j]),
        np.array(["a", "b", "c"]),
        np.array([np.nan, 0.5, 0.5]),
        [0.3, 0.5, 0.2],
    ],
)
def test_banded_circulant_rejects_malformed_arr(arr: npt.NDArray[np.float64]) -> None:
    """The diagonals must be three finite real numbers in a NumPy array."""
    with pytest.raises(ValueError, match="arr must be"):
        qla.banded_circulant(3, arr)


def test_banded_circulant_rejects_bad_m() -> None:
    """The register size must be a positive integer."""
    with pytest.raises(ValueError, match="m must be at least 1"):
        qla.banded_circulant(0, ARR)
    with pytest.raises(TypeError, match="m must be an integer"):
        qla.banded_circulant(2.0, ARR)  # type: ignore[arg-type]


def test_unitary_wraps_circuit_with_alpha_one() -> None:
    """A unitary is its own exact block encoding."""
    circuit = QuantumCircuit(2)
    circuit.x(0)
    encoding = qla.unitary(circuit)
    assert encoding.circuit is circuit
    assert (encoding.alpha, encoding.ancillas, encoding.error) == (1.0, 0, 0.0)


def test_unitary_rejects_non_circuit() -> None:
    """Only circuits can be wrapped."""
    with pytest.raises(TypeError, match="circuit must be a QuantumCircuit"):
        qla.unitary("not a circuit")


@pytest.mark.parametrize(
    ("alpha", "ancillas", "error", "message"),
    [
        (0.0, 0, 0.0, "alpha must be positive and finite"),
        (np.nan, 0, 0.0, "alpha must be positive and finite"),
        (1.0, -1, 0.0, "ancillas must be between 0 and 2"),
        (1.0, 3, 0.0, "ancillas must be between 0 and 2"),
        (1.0, 0, -0.1, "error must be non-negative"),
        (1.0, 0, np.nan, "error must be non-negative"),
    ],
)
def test_block_encoding_rejects_inconsistent_fields(
    alpha: float, ancillas: int, error: float, message: str
) -> None:
    """An encoding cannot be created in an invalid state."""
    with pytest.raises(ValueError, match=message):
        qla.BlockEncoding(QuantumCircuit(2), alpha, ancillas, error)


def test_block_encoding_is_immutable_and_comparable() -> None:
    """Fields are read-only; equality compares every field."""
    encoding = qla.unitary(QuantumCircuit(1))
    assert encoding == qla.unitary(QuantumCircuit(1))
    assert encoding != qla.BlockEncoding(QuantumCircuit(1), 2.0, 0, 0.0)
    assert encoding != "something else"  # type: ignore[comparison-overlap]
    with pytest.raises(dataclasses.FrozenInstanceError):
        encoding.alpha = 2.0  # type: ignore[misc]


def test_block_encoding_text_omits_the_circuit() -> None:
    """Both text forms show only the scalar properties."""
    encoding = qla.BlockEncoding(QuantumCircuit(2), 2.0, 1, 0.5)
    assert repr(encoding) == "BlockEncoding(alpha=2.0, ancillas=1, error=0.5)"
    assert str(encoding) == "BlockEncoding with alpha=2.0, ancillas=1, error=0.5"
