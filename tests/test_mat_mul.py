"""Tests of the product of block encodings."""

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st
from qiskit import QuantumCircuit

import qla

from .helpers import banded, encoded_matrix

diagonals = st.tuples(st.floats(-1, 1), st.floats(0, 2), st.floats(-1, 1))


@given(
    m=st.integers(1, 3),
    left=diagonals,
    right=diagonals,
    is_tridiag=st.booleans(),
)
def test_mat_mul_encodes_the_product(
    *,
    m: int,
    left: tuple[float, float, float],
    right: tuple[float, float, float],
    is_tridiag: bool,
) -> None:
    """The encoded block is A @ B, in that order."""
    a, b = np.array(left), np.array(right)
    product = qla.mat_mul(
        qla.banded_circulant(m, a, is_tridiag=is_tridiag),
        qla.banded_circulant(m, b, is_tridiag=is_tridiag),
    )
    expected = banded(a, m, periodic=not is_tridiag) @ banded(
        b, m, periodic=not is_tridiag
    )
    assert (product.alpha, product.ancillas, product.error) == (16, 6, 0)
    np.testing.assert_allclose(encoded_matrix(product), expected, atol=1e-7)


def test_mat_mul_propagates_scales_errors_and_ancillas() -> None:
    """The properties of both factors determine those of the product."""
    a = qla.BlockEncoding(QuantumCircuit(2), 2.0, 1, 0.1)
    b = qla.BlockEncoding(QuantumCircuit(3), 3.0, 2, 0.2)
    product = qla.mat_mul(a, b)
    assert product.alpha == pytest.approx(6.0)
    assert product.error == pytest.approx(2 * 0.2 + 3 * 0.1 + 0.1 * 0.2)
    assert product.ancillas == a.ancillas + b.ancillas


def test_mat_mul_error_bounds_the_true_error() -> None:
    """Regression: the bound used to be exceeded when both factors had an error."""
    a = qla.BlockEncoding(QuantumCircuit(1), 2.0, 0, 0.1)
    b = qla.BlockEncoding(QuantumCircuit(2), 3.0, 1, 0.2)
    product = qla.mat_mul(a, b)
    target = (2.0 + 0.1) * (3.0 + 0.2) * np.eye(2)
    actual = np.linalg.norm(encoded_matrix(product) - target, ord=2)
    assert actual == pytest.approx(product.error)


def test_mat_mul_rejects_incompatible_inputs() -> None:
    """Both factors must be block encodings of matrices of the same size."""
    a = qla.unitary(QuantumCircuit(1))
    with pytest.raises(TypeError, match="must both be BlockEncoding"):
        qla.mat_mul(a, "not a block encoding")  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="must both be BlockEncoding"):
        qla.mat_mul("not a block encoding", a)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="same number of qubits"):
        qla.mat_mul(a, qla.unitary(QuantumCircuit(2)))
