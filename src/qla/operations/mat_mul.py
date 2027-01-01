"""Product of block-encoded matrices."""

from qiskit import QuantumCircuit, QuantumRegister

from qla.block_encoding import BlockEncoding


def mat_mul(A: BlockEncoding, B: BlockEncoding) -> BlockEncoding:
    """Block-encode the matrix product A @ B.

    Args:
        A: Block encoding of the left factor.
        B: Block encoding of the right factor, for a matrix of the same size.

    Returns:
        A block encoding with alpha = alpha_A * alpha_B, the ancillas of A followed
        by those of B, and error = alpha_A * error_B + alpha_B * error_A
        + error_A * error_B.

    Raises:
        TypeError: If either argument is not a BlockEncoding.
        ValueError: If the matrices have different sizes.

    Example:
        >>> import numpy as np
        >>> import qla
        >>> a = qla.block_encoding.banded_circulant(2, np.array([0.3, 0.5, 0.2]))
        >>> qla.mat_mul(a, a)
        BlockEncoding(alpha=16, ancillas=6, error=0.0)
    """
    if not isinstance(A, BlockEncoding) or not isinstance(B, BlockEncoding):
        msg = "A and B must both be BlockEncoding objects."
        raise TypeError(msg)
    size = A.circuit.num_qubits - A.ancillas
    if B.circuit.num_qubits - B.ancillas != size:
        msg = "A and B must encode matrices on the same number of qubits."
        raise ValueError(msg)

    a_ancillas = QuantumRegister(A.ancillas, name="A_ancillas")
    b_ancillas = QuantumRegister(B.ancillas, name="B_ancillas")
    system = QuantumRegister(size, name="qreg")
    circuit = QuantumCircuit(a_ancillas, b_ancillas, system, name="MATMUL")
    circuit.append(B.circuit, [*b_ancillas, *system])
    circuit.append(A.circuit, [*a_ancillas, *system])

    return BlockEncoding(
        circuit,
        alpha=A.alpha * B.alpha,
        ancillas=A.ancillas + B.ancillas,
        error=A.alpha * B.error + B.alpha * A.error + A.error * B.error,
    )
