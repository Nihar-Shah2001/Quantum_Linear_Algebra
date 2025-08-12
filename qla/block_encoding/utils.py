from qiskit import QuantumCircuit
import qiskit.circuit.library as qulib
import numpy as np


def _diffusion(n: int) -> QuantumCircuit:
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
    
def _OA_circuit(n: int, m: int, arr: list[float], is_tridiag: bool) -> QuantumCircuit:
    """
    Construct the OA (Oracle A) circuit.

    Parameters
    ----------
    n : int
        Number of ancilla qubits.
    m : int
        Number of operator register qubits.
    arr : list[float]
        Coefficients [beta, alpha, gamma] for diagonals.
    is_tridiag : bool
        Whether the matrix is tridiagonal.

    Returns
    -------
    QuantumCircuit
        OA subcircuit.
    """
    theta0 = 2 * np.arccos(arr[1] - 1)
    theta1 = 2 * np.arccos(arr[0])
    theta2 = 2 * np.arccos(arr[2])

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

def _Lshift(m: int) -> QuantumCircuit:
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

def _Rshift(m: int) -> QuantumCircuit:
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

def _OC_circuit(n: int, m: int) -> QuantumCircuit:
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
    Oc.append(_Lshift(m).to_gate().control(1),
                [1] + list(range(n, n + m)))

    # Right Shift
    Oc.append(_Rshift(m).to_gate().control(1),
                [0] + list(range(n, n + m)))

    return Oc