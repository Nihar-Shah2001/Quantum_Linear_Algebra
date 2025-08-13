"""
hadamard_test.py
"""
import numpy as np
from qiskit import QuantumCircuit
from qla.block_encoding.block_encoding import BlockEncoding

def hadamard_test(
        unitary: BlockEncoding) -> BlockEncoding:
    """
    Returns a Hadamard test circuit.

    Parameters:
    unitary (BlockEncoding): The block encoding of the unitary operator to be tested.
    
    The Hadamard test is used to estimate the expectation value of a unitary operator
    with respect to a quantum state. It is commonly used in quantum algorithms for
    estimating eigenvalues or other properties of quantum states.
    
    Returns:
    BlockEncoding: A BlockEncoding object representing the Hadamard test circuit.
    """
    hadtest = BlockEncoding()
    hadtest._circuit = QuantumCircuit(unitary.circuit.num_qubits + 1, name="Hadamard Test")
    hadtest._circuit.h(0)  # Apply Hadamard gate to the first qubit
    hadtest._circuit.append((unitary.circuit).to_gate().control(1),range(0, unitary.circuit.num_qubits + 1))
    hadtest._circuit.h(0)

    hadtest._alpha = unitary.alpha
    hadtest._ancillas = unitary.ancillas + 1
    hadtest._error = unitary.error  # Assuming the error is the same as the unitary's error
    
    return hadtest