"""Oracles of the sparse block encoding of Camps et al. (2024).

The qubits are, in order: one value qubit, two select qubits that choose the
diagonal, and the m matrix qubits with the most significant bit first.
"""

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RYGate, XGate


def diffusion(n: int) -> QuantumCircuit:
    """Return the circuit that maps |0...0> to the uniform superposition."""
    circuit = QuantumCircuit(n, name="Diffusion")
    circuit.h(range(n))
    return circuit


def oa_circuit(
    m: int, arr: tuple[float, float, float], *, is_tridiag: bool
) -> QuantumCircuit:
    """Return the oracle that loads the value of the selected diagonal.

    Args:
        m: Number of matrix qubits.
        arr: Scaled sub-, main- and super-diagonal values.
        is_tridiag: Whether to zero the two corner entries.
    """
    beta, main, gamma = arr
    theta_main = 2 * np.arccos(main - 1)
    theta_sub = 2 * np.arccos(beta)
    theta_super = 2 * np.arccos(gamma)

    circuit = QuantumCircuit(m + 3, name="OA")
    for state, theta in (("00", theta_main), ("01", theta_sub), ("10", theta_super)):
        gate = RYGate(theta).control(2, ctrl_state=state, annotated=False)
        circuit.append(gate, [2, 1, 0])

    if is_tridiag:
        # Top up the rotation to pi, which zeroes the entry, in the wrapping column.
        for state, theta in (
            ("01" + "1" * m, theta_sub),
            ("10" + "0" * m, theta_super),
        ):
            gate = RYGate(np.pi - theta).control(
                m + 2, ctrl_state=state, annotated=False
            )
            circuit.append(gate, circuit.qubits[::-1])
    return circuit


def shift_circuit(m: int, *, up: bool) -> QuantumCircuit:
    """Return the cyclic shift |j> -> |j+1 mod 2^m>, or |j-1 mod 2^m> if not up."""
    circuit = QuantumCircuit(m, name="Lshift" if up else "Rshift")
    for i in range(m - 1):
        controls = m - i - 1
        state = ("1" if up else "0") * controls
        gate = XGate().control(controls, ctrl_state=state, annotated=False)
        circuit.append(gate, range(m - 1, i - 1, -1))
    circuit.x(m - 1)
    return circuit


def oc_circuit(m: int) -> QuantumCircuit:
    """Return the oracle that maps a column index to the row on the chosen diagonal."""
    circuit = QuantumCircuit(m + 2, name="Oc")
    matrix_qubits = range(2, m + 2)
    for control, up in ((1, True), (0, False)):
        gate = shift_circuit(m, up=up).to_gate().control(1, annotated=False)
        circuit.append(gate, [control, *matrix_qubits])
    return circuit
