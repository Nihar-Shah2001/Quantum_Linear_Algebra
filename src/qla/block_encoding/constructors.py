"""Functions that construct block encodings."""

import math

import numpy as np
import numpy.typing as npt
from qiskit import QuantumCircuit

from qla._validation import positive_int

from ._oracles import diffusion, oa_circuit, oc_circuit
from .block_encoding import BlockEncoding

# Two qubits select the diagonal and one holds the value of the matrix entry.
_SELECT_QUBITS = 2
_ANCILLAS = _SELECT_QUBITS + 1


def unitary(circuit: QuantumCircuit) -> BlockEncoding:
    """Wrap a unitary circuit as an exact block encoding of itself.

    Args:
        circuit: The circuit to wrap. It is not copied.

    Returns:
        A block encoding with alpha = 1, no ancillas and no error.

    Raises:
        TypeError: If circuit is not a QuantumCircuit.

    Example:
        >>> from qiskit import QuantumCircuit
        >>> import qla
        >>> qla.block_encoding.unitary(QuantumCircuit(2))
        BlockEncoding(alpha=1.0, ancillas=0, error=0.0)
    """
    return BlockEncoding(circuit, alpha=1.0, ancillas=0, error=0.0)


def banded_circulant(
    m: int,
    arr: npt.NDArray[np.floating | np.integer],
    alpha: float = 1,
    *,
    is_tridiag: bool = False,
) -> BlockEncoding:
    """Block-encode a banded circulant or tridiagonal matrix.

    Follows D. Camps, L. Lin, R. Van Beeumen and C. Yang, "Explicit quantum circuits
    for block encodings of certain sparse matrices", SIAM J. Matrix Anal. Appl.
    45(1), 801-827 (2024).

    Args:
        m: Number of qubits the matrix acts on; the matrix has 2^m rows.
        arr: The sub-, main- and super-diagonal values [beta, a, gamma].
        alpha: Scale that arr is divided by. It must be large enough that
            ``|beta| <= alpha``, ``0 <= a <= 2 * alpha`` and ``|gamma| <= alpha``.
        is_tridiag: Drop the two corner entries that make the matrix periodic.

    Returns:
        An exact block encoding with normalisation 4 * alpha and 3 ancillas. The
        first matrix qubit is the most significant bit of the matrix index.

    Raises:
        TypeError: If m is not an integer.
        ValueError: If m, arr or alpha is out of range.

    Example:
        >>> import numpy as np
        >>> import qla
        >>> arr = np.array([0.3, 0.5, 0.2])
        >>> qla.block_encoding.banded_circulant(4, arr, is_tridiag=True)
        BlockEncoding(alpha=4, ancillas=3, error=0.0)
    """
    m = positive_int(m, "m")
    if not (alpha > 0 and math.isfinite(alpha)):
        msg = f"alpha must be positive and finite, got {alpha}."
        raise ValueError(msg)
    if (
        not isinstance(arr, np.ndarray)
        or arr.shape != (_ANCILLAS,)
        or arr.dtype.kind not in "iuf"
        or not np.isfinite(arr).all()
    ):
        msg = "arr must be a NumPy array of 3 finite real numbers [beta, a, gamma]."
        raise ValueError(msg)

    beta, main, gamma = (float(value) for value in arr / alpha)
    # The circuit applies arccos to each of these.
    if max(abs(beta), abs(main - 1), abs(gamma)) > 1:
        msg = (
            "arr / alpha must satisfy |beta| <= 1, 0 <= a <= 2 and |gamma| <= 1, "
            f"got {[beta, main, gamma]}. Increase alpha to scale the entries down."
        )
        raise ValueError(msg)

    circuit = QuantumCircuit(_ANCILLAS + m, name="BlockEncoding")
    select = range(1, _ANCILLAS)
    circuit.append(diffusion(_SELECT_QUBITS), select)
    circuit.append(
        oa_circuit(m, (beta, main, gamma), is_tridiag=is_tridiag), circuit.qubits
    )
    circuit.append(oc_circuit(m), circuit.qubits[1:])
    circuit.append(diffusion(_SELECT_QUBITS), select)
    return BlockEncoding(circuit, alpha=4 * alpha, ancillas=_ANCILLAS, error=0.0)
