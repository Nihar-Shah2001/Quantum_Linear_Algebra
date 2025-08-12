"""
hadamard_test.py
"""
import numpy as np
from qiskit import QuantumCircuit

def hadamard_test(
        circ: QuantumCircuit) -> QuantumCircuit:
    """
    Reutrns a Hadamard test circuit.

    Parameters:
    circ (QuantumCircuit): The quantum circuit to apply the Hadamard test on.
    Returns:
    The QuantumCircuit for Hadamard Test.
    """
    # Initialize the results array
    qc = QuantumCircuit(circ.num_qubits + 1)
    qc.h(0)  # Apply Hadamard gate to the first qubit
    qc.append(circ, range(1, circ.num_qubits+1))  # Append the input circuit
    qc.h(0)  # Apply Hadamard gate again to the first qubit

    return qc