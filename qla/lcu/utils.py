from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Operator
import numpy as np

def _validate_unitaries(unitaries: list[UnitaryGate]):
    """Ensure all elements are UnitaryGate or QuantumCircuit."""
    if not isinstance(unitaries, (list)):
        raise TypeError("`unitaries` must be a list.")

    if not np.issubdtype(unitaries.dtype, np.number):
        raise ValueError("arr must be a numeric NumPy array.")
    
    for idx, U in enumerate(unitaries):
        if not isinstance(U, (QuantumCircuit)):
            raise TypeError(
                f"Element at index {idx} is not a QuantumCircuit "
                f"(found {type(U).__name__})."
            )

def _process_unitaries(unitaries: list[UnitaryGate]) -> list[np.ndarray]:
        """Convert all unitaries to numpy arrays for consistency."""
        processed = []
        for u in unitaries:
            if isinstance(u, QuantumCircuit):
                processed.append(Operator(u).data)
            else:
                raise TypeError(
                f"Unsupported unitary type {type(u).__name__}. "
                "Must be QuantumCircuit"
            )
        return processed

def _normalize_coefficients(coefficients: np.ndarray) -> np.ndarray:
    """Normalize the coefficients to ensure their L1 norm is 1, padding to a power of 2 if needed.

    Args:
        coefficients (np.ndarray): A 1D numpy array of real or complex numbers.

    Returns:
        np.ndarray: Normalized coefficients as a complex-valued array.
    """
    # Type check
    if not isinstance(coefficients, np.ndarray):
        raise TypeError("`coefficients` must be a numpy array.")

    if not np.issubdtype(coefficients.dtype, np.number):
        raise ValueError("arr must be a numeric NumPy array.")
    
    # Shape check
    if coefficients.ndim != 1:
        raise ValueError("`coefficients` must be a 1D numpy array.")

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
