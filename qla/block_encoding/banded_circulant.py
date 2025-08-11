
import numpy as np
from qiskit import QuantumCircuit
from .utils import _diffusion, _OA_circuit, _Oc_circuit

def banded_circulant(
        m: int, 
        arr: np.ndarray,
        alpha: int = 1,
        is_tridiag: bool = False
        ):
    """
    Block encoding of a banded circulant (optionally tridiagonal) matrix
    using the construction from Camps et al. 2024.

    References:
    Camps, Daan, et al. "Explicit quantum circuits for 
    block encodings of certain sparse matrices." 
    SIAM Journal on Matrix Analysis and Applications 45.1 (2024): 801-827.
    Creates a banded circulant matrix.

    Parameters
    ----------
    m : int
        Number of qubits of the operator register.
    arr : np.ndarray
        [gamma, alpha, beta] for super-, main-, sub-diagonals.
    is_tridiag : bool
        Whether the matrix is tridiagonal.
    alpha: Normalization factor

    Returns
    -------
    QuantumCircuit
        The block encoding quantum circuit.
    """
    # Validate input
    if not isinstance(m, int) or m <= 0:
        raise ValueError("m must be a positive integer.")

    if not isinstance(arr, np.ndarray) or arr.shape != (3,):
        raise ValueError(
            "arr must be a NumPy array of shape (3,), e.g., np.array([gamma, alpha, beta])."
        )

    if not np.issubdtype(arr.dtype, np.number):
        raise ValueError("arr must be a numeric NumPy array.")

    if any(val < -1 or val > 1 for val in [arr[1] - 1, arr[2], arr[0]]):
            raise ValueError(
                "Values gamma, alpha-1, and beta must each be in [-1, 1] for arccos."
            )

    arr = arr / alpha  # Normalize the input array

    # Sparse Block encoding according to paper van Daan Camps 2023 Explicit block encoding of sparse matrices
    n = 2 # Number of Ancilla Qubits
    alpha = 4 * alpha
    num_ancillas = n + 1
    
    blckencd = QuantumCircuit(m + num_ancillas, name="BlockEncoding")
    blckencd.append(_diffusion(n), list(range(1, num_ancillas))) # Diffusion Operator
    blckencd.append(_OA_circuit(n, m, arr, is_tridiag), list(range(0, n + m + 1))) # OA Circuit
    blckencd.append(_Oc_circuit(n, m), list(range(1,  m + num_ancillas))) # OC Circuit
    blckencd.append(_diffusion(n), list(range(1, num_ancillas))) # Diffusion Operator
        
        
    return blckencd
    