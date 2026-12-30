import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator


def encoded_matrix(be, m: int) -> np.ndarray:
    """Return alpha * (top-left 2^m x 2^m block) of a block encoding's unitary.

    The qubits are reversed around the circuit so that the ancillas are the most
    significant bits, as in the run_*.py scripts.
    """
    k = be.circuit.num_qubits
    qc = QuantumCircuit(k)
    for i in range(k // 2):
        qc.swap(i, k - 1 - i)
    qc.append(be.circuit, range(k))
    for i in range(k // 2):
        qc.swap(i, k - 1 - i)
    return be.alpha * Operator(qc).data[: 2**m, : 2**m]


def tridiagonal(arr: np.ndarray, m: int) -> np.ndarray:
    """Tridiagonal matrix with arr = [sub, main, super] diagonals."""
    n = 2**m
    return (
        np.diag([arr[1]] * n)
        + np.diag([arr[0]] * (n - 1), k=-1)
        + np.diag([arr[2]] * (n - 1), k=1)
    )


def circulant(arr: np.ndarray, m: int) -> np.ndarray:
    """Periodic (circulant) version of the tridiagonal matrix."""
    a = tridiagonal(arr, m)
    a[0, -1] = arr[0]
    a[-1, 0] = arr[2]
    return a
