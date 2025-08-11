"""
block_encoding.py
=================

Class-based implementation for block encoding of matrices.
Supports different matrix structures (dense, sparse, tridiagonal).
"""

import numpy as np
from qiskit import QuantumCircuit
import qiskit.circuit.library as qulib
from qiskit.quantum_info import Operator
from dataclasses import dataclass

@dataclass(frozen=True)
class BlockEncodingResult:
    """Container for block encoding output."""
    circuit: QuantumCircuit
    alpha: float
    num_ancillas: int
    error: float


__all__ = ["BlockEncoding"]


class BlockEncoding:
    """
    Class for constructing block encodings of matrices.

    Attributes
    ----------
    alpha : float
        Block encoding factor (||A|| <= alpha).
    num_ancillas : int
        Number of ancilla qubits used for encoding.
    error : float
        Allowed approximation error in the encoding.
    """

    def __init__(self):
        self._circuit = None  # Quantum circuit for block encoding
        self._alpha = None    # Block encoding factor
        self._num_ancillas = None  # Number of Ancillas used
        self._error = None    # Block encoding error

    # ------------------------
    # Properties (Read-only)
    # ------------------------

    @property
    def alpha(self):
        return self._alpha

    @property
    def num_ancillas(self):
        return self._num_ancillas

    @property
    def error(self):
        return self._error

    @property
    def circuit(self):
        return self._circuit

    
    # ------------------------
    # Public API methods
    # ------------------------

    """
    References:
    Camps, Daan, et al. "Explicit quantum circuits for 
    block encodings of certain sparse matrices." 
    SIAM Journal on Matrix Analysis and Applications 45.1 (2024): 801-827.
    """
    def banded_circulant(self, m, arr, is_tridiag=False, alpha=1):
        """
        Block encoding of a banded circulant (optionally tridiagonal) matrix
        using the construction from Camps et al. 2024.

        Parameters
        ----------
        m : int
            Number of qubits of the operator register.
        arr : np.ndarray
            [gamma, alpha, beta] for super-, main-, sub-diagonals.
        is_tridiag : bool
            Whether the matrix is tridiagonal.

        Returns
        -------
        QuantumCircuit
            The block encoding quantum circuit.
        """

        # Single unified validation
        self._validate_banded_circulant_input(m, arr)

        arr = arr / alpha  # Normalize the input array

        # Sparse Block encoding according to paper van Daan Camps 2023 Explicit block encoding of sparse matrices
        n = 2 # Number of Ancilla Qubits
        self._alpha = 4 * alpha
        self._num_ancillas = n + 1
        self._error = 0

        blckencd = QuantumCircuit(n + m + 1, name="BlockEncoding")
        blckencd.append(self._diffusion(n), list(range(1, n + 1))) # Diffusion Operator
        blckencd.append(self._OA_circuit(n, m, arr, is_tridiag), list(range(0, n + m + 1))) # OA Circuit
        blckencd.append(self._Oc_circuit(n, m), list(range(1, n + m + 1))) # OC Circuit
        blckencd.append(self._diffusion(n), list(range(1, n + 1))) # Diffusion Operator
        
        self._circuit = blckencd
        
        return BlockEncodingResult(
        circuit=self._circuit,
        alpha=self._alpha,
        num_ancillas=self._num_ancillas,
        error=self._error
        )

    # ------------------------
    # Private unified validator
    # ------------------------

    def _validate_banded_circulant_input(self, m, arr):
        if not isinstance(m, int) or m <= 0:
            raise ValueError("m must be a positive integer.")

        if not isinstance(arr, np.ndarray) or arr.shape != (3,):
            raise ValueError(
                "arr must be a NumPy array of shape (3,), e.g., np.array([gamma, alpha, beta])."
            )

        if not np.issubdtype(arr.dtype, np.number):
            raise TypeError("All elements of arr must be real numbers.")

        if any(val < -1 or val > 1 for val in [arr[1] - 1, arr[2], arr[0]]):
            raise ValueError(
                "Values gamma, alpha-1, and beta must each be in [-1, 1] for arccos."
            )

            
    # ------------------------
    # Internal helpers
    # ------------------------

    def _diffusion(self, n: int) -> QuantumCircuit:
        """
        Construct a diffusion operator on `n` qubits.

        Parameters
        ----------
        n : int
            Number of qubits.

        Returns
        -------
        QuantumCircuit
            Diffusion subcircuit.
        """
        qc = QuantumCircuit(n, name="Diffusion")
        qc.h(range(n))
        return qc
    
    def _OA_circuit(self, n: int, m: int, arr: list[float], is_tridiag: bool) -> QuantumCircuit:
        """
        Construct the OA (Oracle A) circuit.

        Parameters
        ----------
        n : int
            Number of ancilla qubits.
        m : int
            Number of operator register qubits.
        arr : list[float]
            Coefficients [gamma, alpha, beta] for diagonals.
        is_tridiag : bool
            Whether the matrix is tridiagonal.

        Returns
        -------
        QuantumCircuit
            OA subcircuit.
        """
        theta0 = 2 * np.arccos(arr[1] - 1)
        theta1 = 2 * np.arccos(arr[2])
        theta2 = 2 * np.arccos(arr[0])

        OA = QuantumCircuit(n + m + 1, name="OA")
        OA.append(qulib.RYGate(theta0).control(2, ctrl_state="00"), [2, 1, 0])
        OA.append(qulib.RYGate(theta1).control(2, ctrl_state="01"), [2, 1, 0])
        OA.append(qulib.RYGate(theta2).control(2, ctrl_state="10"), [2, 1, 0])

        if is_tridiag:
            ctrl_str1 = "01" + "1" * m
            ctrl_str2 = "10" + "0" * m
            OA.append(qulib.RYGate(np.pi - theta1).control(n + m, ctrl_state=ctrl_str1),
                      list(range(n + m, -1, -1)))
            OA.append(qulib.RYGate(np.pi - theta2).control(n + m, ctrl_state=ctrl_str2),
                      list(range(n + m, -1, -1)))
        return OA

    def _Lshift(self, m: int) -> QuantumCircuit:
        """
        Construct the left shift circuit which shifts the operator register left by one position.

        Parameters
        ----------
        m : int
            Number of qubits in the operator register.

        Returns
        -------
        QuantumCircuit
            Left shift subcircuit.
        """
        Lshift = QuantumCircuit(m, name="Lshift")
        for i in range(m - 1):
            Lshift.append(qulib.XGate().control(m - i - 1), list(range(m - 1, i - 1, -1)))
        Lshift.x(m - 1)
        return Lshift

    def _Rshift(self, m: int) -> QuantumCircuit:
        """
        Construct the right shift circuit which shifts the operator register right by one position.

        Parameters
        ----------
        m : int
            Number of qubits in the operator register.

        Returns
        -------
        QuantumCircuit
            Right shift subcircuit.
        """
        Rshift = QuantumCircuit(m, name="Rshift")
        for i in range(m - 1):
            ctrl_str = '0' * (m - i - 1)
            Rshift.append(qulib.XGate().control(m - i - 1, ctrl_state=ctrl_str),
                          list(range(m - 1, i - 1, -1)))
        Rshift.x(m - 1)
        return Rshift

    def _Oc_circuit(self, n: int, m: int) -> QuantumCircuit:
        """
        Construct the OC (Oracle C) circuit.

        Parameters
        ----------
        n : int
            Number of ancilla qubits.
        m : int
            Number of operator register qubits.

        Returns
        -------
        QuantumCircuit
            OC subcircuit.
        """
        Oc = QuantumCircuit(n + m, name="Oc")

        # Left Shift
        Oc.append(self._Lshift(m).to_gate().control(1),
                  [1] + list(range(n, n + m)))

        Oc.append(self._Rshift(m).to_gate().control(1),
                  [0] + list(range(n, n + m)))

        return Oc
    
    

        
    
