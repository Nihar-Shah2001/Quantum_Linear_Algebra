from qiskit.quantum_info import Operator
from qla.block_encoding.block_encoding import BlockEncoding
import numpy as np

def _validate_inputs(unitaries: list[BlockEncoding], coefficients: np.ndarray):
    """Ensure all elements are BlockEncoding objects."""
    # Type check
    if len(unitaries) != len(coefficients):
        raise ValueError("Number of unitaries must match number of coefficients.")
    
    if not isinstance(coefficients, np.ndarray):
        raise TypeError("`coefficients` must be a numpy array.")

    if not np.issubdtype(coefficients.dtype, np.number):
        raise ValueError("arr must be a numeric NumPy array.")
    
    # Shape check
    if coefficients.ndim != 1:
        raise ValueError("`coefficients` must be a 1D numpy array.")
    
    if not isinstance(unitaries, list):
        raise TypeError("`unitaries` must be a list.")

    for idx, U in enumerate(unitaries):
        if not isinstance(U, BlockEncoding):
            raise TypeError(
                f"Element at index {idx} is not a BlockEncoding "
                f"(found {type(U).__name__})."
            )

    # Check if the number of ancillas is the same for all unitaries
    num_ancillas = set(u.ancillas for u in unitaries)
    if len(num_ancillas) != 1:
        raise ValueError("All BlockEncodings must have the same number of ancillas.")

    # Check if all the alphas are same for all unitaries
    alphas = set(u.alpha for u in unitaries)
    if len(alphas) != 1:
        raise ValueError("All BlockEncodings must have the same alpha value.")
    # Check if all the error are same for all unitaries
    errors = set(u.error for u in unitaries)
    if len(errors) != 1:
        raise ValueError("All BlockEncodings must have the same error value.")
    
    
def _process_unitaries(unitaries: list[BlockEncoding]) -> list[np.ndarray]:
        """Convert all unitaries to numpy arrays for consistency."""
        
        processed = []
        for u in unitaries:
            if isinstance(u, BlockEncoding):
                processed.append(Operator(u.circuit).data)
            else:
                raise TypeError(
                f"Unsupported unitary type {type(u).__name__}. "
                "Must be BlockEncoding."
            )
        return processed

def _normalize_coefficients(coefficients: np.ndarray) -> np.ndarray:
    """Normalize the coefficients to ensure their L1 norm is 1, padding to a power of 2 if needed.

    Args:
        coefficients (np.ndarray): A 1D numpy array of real or complex numbers.

    Returns:
        np.ndarray: Normalized coefficients as a complex-valued array.
    """

    # Pad to next power of 2 if necessary
    length = len(coefficients)
    if not (length and (length & (length - 1)) == 0):  # Not power of two
        next_pow2 = 2 ** int(np.ceil(np.log2(length)))
        coefficients = np.pad(coefficients, (0, next_pow2 - length), 'constant')

    # Check norm
    coeffs = coefficients.astype(complex)
    norm = np.linalg.norm(coeffs, ord=1)
    if norm == 0:
        raise ValueError("Sum of coefficient magnitudes cannot be zero.")

    return coeffs / norm
