"""Exhaustive tests of the reversible arithmetic circuits."""

import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

import qla

from .helpers import flatten, run_classically, to_bits


@pytest.mark.parametrize("n", range(1, 6))
def test_adder_maps_every_input_correctly(n: int) -> None:
    """|0>|a>|b> -> |0>|a>|a+b> for all n-bit a and b, leaving a and carries intact."""
    gates = flatten(qla.adder_circ(n))
    for a in range(2**n):
        for b in range(2**n):
            out = run_classically(gates, [0] * n + to_bits(a, n) + to_bits(b, n + 1))
            assert out == [0] * n + to_bits(a, n) + to_bits(a + b, n + 1), (a, b)


@pytest.mark.parametrize("modulus", range(1, 18))
def test_modular_adder_maps_every_input_correctly(modulus: int) -> None:
    """Every valid (a, b) gives (a+b) mod N with a and all work qubits restored."""
    circuit = qla.adder_mod_circ(modulus)
    n = (circuit.num_qubits - 2) // 4
    gates = flatten(circuit)
    for a in range(modulus):
        for b in range(modulus):
            work = [0] * (n + 1)
            out = run_classically(
                gates, [0] * n + to_bits(a, n) + to_bits(b, n + 1) + work
            )
            total = to_bits((a + b) % modulus, n + 1)
            assert out == [0] * n + to_bits(a, n) + total + work, (a, b)


def test_modular_adder_can_be_applied_repeatedly() -> None:
    """Work qubits come back clean, so the circuit composes with itself."""
    modulus, a, b = 5, 3, 4
    circuit = qla.adder_mod_circ(modulus)
    n = (circuit.num_qubits - 2) // 4
    state = [0] * n + to_bits(a, n) + to_bits(b, n + 1) + [0] * (n + 1)
    for repeat in range(1, 4):
        state = run_classically(flatten(circuit), state)
        assert state[2 * n : 3 * n + 1] == to_bits((repeat * a + b) % modulus, n + 1)


def test_adder_acts_linearly_on_superpositions() -> None:
    """Check in full quantum simulation: (|1> + |2>)|3> -> (|1>|4> + |2>|5>)."""
    n = 2
    circuit = QuantumCircuit(3 * n + 1)
    circuit.h(n)
    circuit.cx(n, n + 1)
    circuit.x(n + 1)
    circuit.x([2 * n + 1, 2 * n + 2])
    circuit.append(qla.adder_circ(n), range(3 * n + 1))
    expected = np.zeros(2 ** (3 * n + 1))
    for a, total in ((1, 4), (2, 5)):
        bits = [0] * n + to_bits(a, n) + to_bits(total, n + 1)
        expected[sum(bit << i for i, bit in enumerate(bits))] = np.sqrt(0.5)
    np.testing.assert_allclose(Statevector(circuit).data, expected, atol=1e-10)


@pytest.mark.parametrize("value", [0, -1])
def test_sizes_must_be_positive(value: int) -> None:
    """Zero and negative sizes are rejected."""
    with pytest.raises(ValueError, match="n must be at least 1"):
        qla.adder_circ(value)
    with pytest.raises(ValueError, match="N must be at least 1"):
        qla.adder_mod_circ(value)


def test_sizes_must_be_integers() -> None:
    """Floats are rejected, NumPy integers are accepted."""
    with pytest.raises(TypeError, match="n must be an integer"):
        qla.adder_circ(2.0)  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="N must be an integer"):
        qla.adder_mod_circ(2.0)  # type: ignore[arg-type]
    size: int = np.int64(2)  # type: ignore[assignment]
    assert qla.adder_circ(size).num_qubits == qla.adder_circ(2).num_qubits
