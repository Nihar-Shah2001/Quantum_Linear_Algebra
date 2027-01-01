"""Tests of the tensor product of block encodings."""

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st
from qiskit import QuantumCircuit
from qiskit.circuit.random import random_circuit

import qla

from .helpers import banded, encoded_matrix


@given(
    sizes=st.tuples(st.integers(1, 3), st.integers(1, 3)),
    ancillas=st.tuples(st.integers(0, 3), st.integers(0, 3)),
    seed=st.integers(0, 2**32 - 2),
)
def test_tensor_encodes_the_kronecker_product(
    sizes: tuple[int, int], ancillas: tuple[int, int], seed: int
) -> None:
    """The encoded block is kron(A, B), for any sizes and ancilla counts."""
    a, b = (
        qla.BlockEncoding(
            random_circuit(size, 3, seed=seed + i), 1.0 + i, min(count, size), 0.0
        )
        for i, (size, count) in enumerate(zip(sizes, ancillas, strict=True))
    )
    product = qla.tensor(a, b)
    assert product.alpha == pytest.approx(a.alpha * b.alpha)
    assert product.ancillas == a.ancillas + b.ancillas
    np.testing.assert_allclose(
        encoded_matrix(product),
        np.kron(encoded_matrix(a), encoded_matrix(b)),
        atol=1e-10,
    )


def test_tensor_builds_a_two_dimensional_laplacian() -> None:
    """L x I + I x L can be summed by lcu, because both terms have equal properties."""
    arr = np.array([-1.0, 2.0, -1.0])
    laplacian = qla.banded_circulant(2, arr, is_tridiag=True)
    identity = qla.unitary(QuantumCircuit(2))
    terms = [qla.tensor(laplacian, identity), qla.tensor(identity, laplacian)]
    result = qla.lcu(terms, np.ones(2))

    matrix = banded(arr, 2, periodic=False)
    expected = np.kron(matrix, np.eye(4)) + np.kron(np.eye(4), matrix)
    assert (result.alpha, result.ancillas, result.error) == (8, 4, 0)
    np.testing.assert_allclose(encoded_matrix(result), expected, atol=1e-7)


def test_tensor_error_bounds_the_true_error() -> None:
    """The bound is attained when both matrices are larger than their encodings."""
    a = qla.BlockEncoding(QuantumCircuit(1), 2.0, 0, 0.1)
    b = qla.BlockEncoding(QuantumCircuit(2), 3.0, 1, 0.2)
    product = qla.tensor(a, b)
    target = np.kron((2.0 + 0.1) * np.eye(2), (3.0 + 0.2) * np.eye(2))
    actual = np.linalg.norm(encoded_matrix(product) - target, ord=2)
    assert product.error == pytest.approx(2 * 0.2 + 3 * 0.1 + 0.1 * 0.2)
    assert actual == pytest.approx(product.error)


def test_tensor_rejects_wrong_types() -> None:
    """Both factors must be block encodings."""
    a = qla.unitary(QuantumCircuit(1))
    with pytest.raises(TypeError, match="must both be BlockEncoding"):
        qla.tensor(a, QuantumCircuit(1))
    with pytest.raises(TypeError, match="must both be BlockEncoding"):
        qla.tensor(QuantumCircuit(1), a)
