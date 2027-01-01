"""Tests of the Hadamard test."""

import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.circuit.random import random_circuit
from qiskit.exceptions import QiskitError
from qiskit.quantum_info import Statevector

import qla

from .helpers import banded, circuit_matrix


@pytest.mark.parametrize("seed", range(5))
def test_ancilla_statistics_give_the_expectation_value(seed: int) -> None:
    """P(ancilla = 0) = (1 + Re<0|U|0>) / 2."""
    circuit = random_circuit(2, 3, seed=seed)
    result = qla.hadamard_test(qla.unitary(circuit))
    probability = Statevector(result.circuit).probabilities([0])[0]
    expectation = circuit_matrix(circuit)[0, 0].real
    assert probability == pytest.approx((1 + expectation) / 2)


def test_estimates_an_encoded_matrix_element() -> None:
    """Regression: nested circuits, as in products, used to crash the test."""
    arr = np.array([0.3, 0.5, 0.2])
    encoding = qla.mat_mul(qla.banded_circulant(1, arr), qla.banded_circulant(1, arr))
    result = qla.hadamard_test(encoding)
    probability = Statevector(result.circuit).probabilities([0])[0]
    matrix = banded(arr, 1, periodic=True)
    estimate = result.alpha * (2 * probability - 1)
    assert estimate == pytest.approx((matrix @ matrix)[0, 0])


def test_adds_one_ancilla_and_keeps_the_scale() -> None:
    """Only the ancilla count changes."""
    encoding = qla.banded_circulant(2, np.array([0.3, 0.5, 0.2]))
    result = qla.hadamard_test(encoding)
    assert result.ancillas == encoding.ancillas + 1
    assert result.circuit.num_qubits == encoding.circuit.num_qubits + 1
    assert (result.alpha, result.error) == (encoding.alpha, encoding.error)


def test_rejects_measurements() -> None:
    """Only unitary circuits can be controlled."""
    measured = QuantumCircuit(1, 1)
    measured.measure(0, 0)
    with pytest.raises(QiskitError):
        qla.hadamard_test(qla.unitary(measured))


def test_rejects_other_types() -> None:
    """A bare circuit must be wrapped first."""
    with pytest.raises(TypeError, match="unitary must be a BlockEncoding"):
        qla.hadamard_test(random_circuit(1, 1, seed=0))
