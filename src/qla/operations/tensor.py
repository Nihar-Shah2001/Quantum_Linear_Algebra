"""Tensor product of block-encoded matrices."""

from qiskit import QuantumCircuit, QuantumRegister

from qla.block_encoding import BlockEncoding


def tensor(A: BlockEncoding, B: BlockEncoding) -> BlockEncoding:
    """Block-encode the tensor (Kronecker) product of two block-encoded matrices.

    The two circuits act on separate qubits, so they run in parallel. The matrix
    qubits of A come before those of B, which matches ``numpy.kron(A, B)`` when the
    first matrix qubit is the most significant bit.

    Args:
        A: Block encoding of the left factor.
        B: Block encoding of the right factor. The matrices can have different sizes.

    Returns:
        A block encoding with alpha = alpha_A * alpha_B, the ancillas of A followed
        by those of B, and error = alpha_A * error_B + alpha_B * error_A
        + error_A * error_B.

    Raises:
        TypeError: If either argument is not a BlockEncoding.

    Example:
        >>> import numpy as np
        >>> from qiskit import QuantumCircuit
        >>> import qla
        >>> a = qla.block_encoding.banded_circulant(2, np.array([0.3, 0.5, 0.2]))
        >>> identity = qla.block_encoding.unitary(QuantumCircuit(1))
        >>> qla.tensor(a, identity)
        BlockEncoding(alpha=4.0, ancillas=3, error=0.0)
    """
    if not isinstance(A, BlockEncoding) or not isinstance(B, BlockEncoding):
        msg = "A and B must both be BlockEncoding objects."
        raise TypeError(msg)

    a_ancillas = QuantumRegister(A.ancillas, name="A_ancillas")
    b_ancillas = QuantumRegister(B.ancillas, name="B_ancillas")
    a_system = QuantumRegister(A.circuit.num_qubits - A.ancillas, name="A_qreg")
    b_system = QuantumRegister(B.circuit.num_qubits - B.ancillas, name="B_qreg")
    circuit = QuantumCircuit(a_ancillas, b_ancillas, a_system, b_system, name="TENSOR")
    circuit.append(A.circuit, [*a_ancillas, *a_system])
    circuit.append(B.circuit, [*b_ancillas, *b_system])

    return BlockEncoding(
        circuit,
        alpha=A.alpha * B.alpha,
        ancillas=A.ancillas + B.ancillas,
        error=A.alpha * B.error + B.alpha * A.error + A.error * B.error,
    )
