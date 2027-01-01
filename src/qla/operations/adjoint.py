"""Adjoint of a block-encoded matrix."""

from qla._circuits import as_gate
from qla.block_encoding import BlockEncoding


def adjoint(A: BlockEncoding) -> BlockEncoding:
    """Block-encode the adjoint (conjugate transpose) of a block-encoded matrix.

    The circuit is the inverse of the circuit of A. Its block is the adjoint of the
    original block, because the same ancillas are ``|0>`` before and after.

    Args:
        A: Block encoding of the matrix. It is not modified.

    Returns:
        A block encoding with the same alpha, ancillas and error as A.

    Raises:
        TypeError: If A is not a BlockEncoding.
        qiskit.exceptions.QiskitError: If the circuit contains an operation that is
            not unitary, such as a measurement.

    Example:
        >>> import numpy as np
        >>> import qla
        >>> a = qla.block_encoding.banded_circulant(2, np.array([0.3, 0.5, 0.2]))
        >>> qla.adjoint(a)
        BlockEncoding(alpha=4, ancillas=3, error=0.0)
    """
    if not isinstance(A, BlockEncoding):
        msg = "A must be a BlockEncoding object."
        raise TypeError(msg)

    circuit = A.circuit.copy_empty_like(name="ADJOINT")
    circuit.global_phase = 0  # as_gate includes the phase
    circuit.append(as_gate(A.circuit).inverse(), circuit.qubits)
    return BlockEncoding(circuit, alpha=A.alpha, ancillas=A.ancillas, error=A.error)
