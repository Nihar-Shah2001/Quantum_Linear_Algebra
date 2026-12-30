import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.circuit.random import random_circuit
from qiskit.quantum_info import Operator

import qla


def lcu_matrix(be, m: int) -> np.ndarray:
    """alpha * top-left block of an LCU circuit, extracted as in run_lcu_circuit.py.

    lcu() puts its ancillas on the low qubits, so only the operator qubits are
    reversed before reading the block.
    """
    anc = be.ancillas
    qc = QuantumCircuit(anc + m)
    for i in range(m // 2):
        qc.swap(anc + i, anc + m - 1 - i)
    qc.append(be.circuit, range(anc + m))
    for i in range(m // 2):
        qc.swap(anc + i, anc + m - 1 - i)
    return be.alpha * Operator(qc.reverse_bits()).data[: 2**m, : 2**m]


@pytest.mark.parametrize("n_terms, seed", [(2, 1), (3, 7), (4, 11)])
def test_lcu_encodes_weighted_sum_of_unitaries(n_terms, seed):
    m = 2
    rng = np.random.default_rng(seed)
    circuits = [random_circuit(m, 2, seed=seed + i) for i in range(n_terms)]
    unitaries = [qla.block_encoding.unitary(c) for c in circuits]
    coeffs = rng.random(n_terms)

    be = qla.lcu(unitaries, coeffs)

    expected = sum(c * Operator(u).data for c, u in zip(coeffs, circuits))
    assert np.isclose(be.alpha, np.linalg.norm(coeffs, ord=1))
    assert be.ancillas == int(np.ceil(np.log2(n_terms)))
    assert np.allclose(lcu_matrix(be, m), expected, atol=1e-8)


def test_hadamard_test_adds_one_ancilla():
    u = qla.block_encoding.unitary(random_circuit(2, 2, seed=3))
    lcu = qla.lcu([u, u], np.array([0.4, 0.6]))
    ht = qla.hadamard_test(lcu)
    assert ht.ancillas == lcu.ancillas + 1
    assert ht.alpha == lcu.alpha
    assert ht.circuit.num_qubits == lcu.circuit.num_qubits + 1
