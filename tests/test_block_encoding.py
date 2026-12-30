import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

import qla
from qla.block_encoding import BlockEncoding

from .helpers import circulant, encoded_matrix, tridiagonal

ARR = np.array([0.3, 0.5, 0.2])


@pytest.mark.parametrize("m", [2, 3])
def test_tridiagonal_block_encoding_is_exact(m):
    be = qla.block_encoding.banded_circulant(m, ARR, is_tridiag=True, alpha=1)
    assert be.alpha == 4 and be.ancillas == 3 and be.error == 0
    assert np.allclose(encoded_matrix(be, m), tridiagonal(ARR, m), atol=1e-9)


@pytest.mark.parametrize("m", [2, 3])
def test_circulant_block_encoding_is_exact(m):
    be = qla.block_encoding.banded_circulant(m, ARR, is_tridiag=False, alpha=1)
    assert np.allclose(encoded_matrix(be, m), circulant(ARR, m), atol=1e-9)


def test_unitary_wraps_circuit_with_alpha_one():
    qc = QuantumCircuit(2)
    qc.x(0)
    be = qla.block_encoding.unitary(qc)
    assert (be.alpha, be.ancillas, be.error) == (1.0, 0, 0.0)
    assert np.allclose(Operator(be.circuit).data, Operator(qc).data)


def test_unitary_rejects_non_circuit():
    with pytest.raises(TypeError):
        BlockEncoding().unitary("not a circuit")


@pytest.mark.parametrize(
    "m, arr",
    [
        (0, ARR),                              # m must be positive
        (3, np.array([0.5, 1.0])),             # wrong length
        (3, np.array([0.5, 1.0, 0.5j])),       # complex values
        (3, np.array([0.5, 3.0, 0.5])),        # alpha - 1 outside [-1, 1]
        (3, np.array([1.5, 1.0, 0.5])),        # beta outside [-1, 1]
    ],
)
def test_banded_circulant_rejects_invalid_input(m, arr):
    with pytest.raises(ValueError):
        BlockEncoding().banded_circulant(m, arr)
