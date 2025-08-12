"""
block_encoding.py

This module provides a class for constructing block encodings of matrices.
"""

from dataclasses import dataclass
from qiskit import QuantumCircuit
from .utils import _diffusion, _OA_circuit, _OC_circuit
import numpy as np

@dataclass(frozen = True)
class BlockEncodingResult:
    """
    A dataclass to hold the result of a block encoding operation.

    Attributes:
        circuit (QuantumCircuit): The quantum circuit representing the block encoding.
        alpha (float): The block encoding factor (scaling factor).
        ancillas (int): The number of ancilla qubits used in the block encoding.
        error (float): The error associated with the block encoding.
    """
    circuit: QuantumCircuit
    alpha: float
    ancillas: int
    error: float
    
class BlockEncoding:
    """
    Class for constructing block encodings of matrices.
    
    Attributes:
        circuit (QuantumCircuit): The quantum circuit representing the block encoding.
        alpha (float): The scaling factor for the block encoding.
        ancillas (int): The number of ancilla qubits used in the block encoding.
        error (float): The error associated with the block encoding.
    """

    def __init__(self) -> None:
        self._circuit = None
        self._alpha = None
        self._ancillas = None
        self._error = None

    @property
    def alpha(self):
        return self._alpha
    
    @property
    def ancillas(self):
        return self._ancillas
    
    @property
    def error(self):
        return self._error

    @property
    def circuit(self):
        return self._circuit

    def banded_circulant(self,
            m: int, 
            arr: np.ndarray,
            alpha: float = 1,
            is_tridiag: bool = False
            ) -> BlockEncodingResult:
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
            [beta, alpha, gamma] for sub-, main-, super-diagonals.
        is_tridiag : bool
            Whether the matrix is tridiagonal.
        alpha: Normalization factor
        
        Returns
        -------
        BlockEncodingResult
            A dataclass containing the quantum circuit, alpha, number of ancillas, and error.

        Example:
            >>> import numpy as np
            >>> from qiskit import QuantumCircuit
            >>> import qla
            >>> m = 4  # Number of qubits for the operator register
            >>> arr = np.random.rand(3)
            >>> alpha = 1  # Normalization factor
            >>> is_tridiag = True  # Whether the matrix is tridiagonal
            >>> result = qla.block_encoding.banded_circulant(m, arr, alpha=alpha, is_tridiag=True)
            >>> circ = result.circuit
            >>> alpha = result.alpha
            >>> ancillas = result.ancillas
            >>> error = result.error
        """
        # Validate input
        def validate_banded_circulant_inputs(m: int, arr: np.ndarray) -> None:
            if not isinstance(m, int) or m <= 0:
                raise ValueError("m must be a positive integer.")

            # Check if the inputs in array are only real values and not complex values
            if not np.isrealobj(arr):
                raise ValueError("arr must be a real-valued NumPy array.")

            if not isinstance(arr, np.ndarray) or arr.shape != (3,):
                raise ValueError(
                    "arr must be a NumPy array of shape (3,), e.g., np.array([beta, alpha, gamma])."
                )

            if not np.issubdtype(arr.dtype, np.number):
                raise ValueError("arr must be a numeric NumPy array.")

            if any(val < -1 or val > 1 for val in [arr[1] - 1, arr[2], arr[0]]):
                    raise ValueError(
                        "Values beta, alpha-1, and gamma must each be in [-1, 1] for arccos."
                    )
        validate_banded_circulant_inputs(m, arr)
        
        arr = arr / alpha  # Normalize the input array
        # if (arr[1] + np.abs(arr[0]) + np.abs(arr[2]) > 1):
        #     raise ValueError("Normalized array values must satisfy |beta| + alpha + |gamma| ≤ 1.")
        
        # Sparse Block encoding according to paper van Daan Camps 2023 Explicit block encoding of sparse matrices
        n = 2 # Number of Ancilla Qubits
        self._alpha = 4 * alpha
        self._ancillas = n + 1
        self._error = 0
        
        blckencd = QuantumCircuit(m + self._ancillas, name="BlockEncoding")
        blckencd.append(_diffusion(n), list(range(1, self._ancillas))) # Diffusion Operator
        blckencd.append(_OA_circuit(n, m, arr, is_tridiag), list(range(0, m + self._ancillas))) # OA Circuit
        blckencd.append(_OC_circuit(n, m), list(range(1,  m + self._ancillas))) # OC Circuit
        blckencd.append(_diffusion(n), list(range(1, self._ancillas))) # Diffusion Operator

        self._circuit = blckencd

        return BlockEncodingResult(
        circuit = self._circuit,
        alpha = self._alpha,
        ancillas = self._ancillas,
        error = self._error
        )
    
    # This is outside the class!
def banded_circulant(m: int, arr: np.ndarray, alpha: float = 1, is_tridiag: bool = False) -> BlockEncodingResult:
    """
    Module-level convenience function for block encoding of a banded circulant matrix.
    """
    return BlockEncoding().banded_circulant(m, arr, alpha=alpha, is_tridiag=is_tridiag)