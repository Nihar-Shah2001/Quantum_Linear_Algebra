"""
mat_mul.py

Implementation of Product of Block-encoded matrices
"""
from qla.block_encoding.block_encoding import BlockEncoding
from qiskit import QuantumRegister, QuantumCircuit

def mat_mul(A: BlockEncoding, B: BlockEncoding) -> BlockEncoding:
    """
    Construct a BlockEncoding object representing the block-encoding of 
    the product of block-encoded matrices
    
    Args:
        unitaries(list):
            (list) BlockEncoding: List of BlockEncoding objects.

    Returns:
        BlockEncoding: A new BlockEncoding object for the Product of Block-encoded matrices.
    """
    Aancs = QuantumRegister(A.ancillas, name="A_ancillas")
    Bancs = QuantumRegister(B.ancillas, name="B_ancillas")
    qubs = QuantumRegister(A.circuit.num_qubits - A.ancillas, name="qreg")
    
    mat_mul_circ = QuantumCircuit(Aancs, Bancs, qubs, name="MATMUL")
    
    mat_mul_circ.append(B.circuit, Bancs[:] + qubs[:])
    mat_mul_circ.append(A.circuit, Aancs[:] + qubs[:])
    
    
    matmul = BlockEncoding()
    matmul._circuit = mat_mul_circ
    matmul._alpha = A.alpha * B.alpha
    matmul._ancillas = A.ancillas + B.ancillas
    matmul._error = A.alpha * B.error + B.alpha * A.error

    return matmul