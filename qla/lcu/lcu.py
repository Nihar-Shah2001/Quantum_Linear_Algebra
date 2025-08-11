"""
lcu.py
======

Implementation of Linear Combination of Unitaries (LCU) method.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import StatePreparation, UnitaryGate
from .utils import _normalize_coefficients, _validate_unitaries, _process_unitaries

def lcu(
    unitaries: list[QuantumCircuit],
    coefficients: np.ndarray
) -> QuantumCircuit:
    """
    Construct a Linear Combination of Unitaries (LCU) quantum circuit.

    Args:
        unitaries (list):
            A list of unitary operators, given as Qiskit QuantumCircuit objects.
        coefficients (list):
            A numpy array of real or complex coefficients, same length as `unitaries`.

    Returns:
        QuantumCircuit:
            A quantum circuit implementing the linear combination of the given unitaries.

    Example:
        >>> import numpy as np
        >>> from qiskit import QuantumCircuit
        >>> import qla
        >>> U1 = QuantumCircuit(1)
        >>> U1.x(0)
        >>> U2 = QuantumCircuit(1)
        >>> U2.z(0)
        >>> circ = qla.lcu([U1, U2], np.array([0.5, 0.5]))
    """

    if len(unitaries) != len(coefficients):
        raise ValueError("Number of unitaries must match number of coefficients.")
    
    # Step 1: Validate inputs
    _validate_unitaries(unitaries)
    processed_unitaries = _process_unitaries(unitaries)

    # Step 2: Normalize coefficients for probabilistic interpretation
    normalized_coeffs = _normalize_coefficients(coefficients)

    num_ancillas = int(np.ceil(np.log2(len(processed_unitaries))))
    num_qubits = int(np.log2(processed_unitaries[0].shape[0]))
    total_qubits = num_ancillas + num_qubits
    
    lcu_circuit = QuantumCircuit(total_qubits, name="LCU")

    # Step 1: Prepare Oracle
    prepare_circuit = StatePreparation(np.sqrt(normalized_coeffs))
    lcu_circuit.append(prepare_circuit, list(reversed(range(num_ancillas))))

    # Step 2: Select Oracle
    select_circuit = QuantumCircuit(total_qubits, name="SELECT")
    for i, U in enumerate(processed_unitaries):
        # Create controlled unitary with proper control state formatting
        ctrl_state = format(i, f'0{num_ancillas}b')[::-1]  # Ensure proper bit width
        controlled_u = UnitaryGate(U, label=f'U_{i}').control(
            num_ancillas,
            ctrl_state=ctrl_state
            )
            # Apply to all qubits (ancilla qubits as controls, system qubits as targets)
        select_circuit.append(controlled_u, list(range(total_qubits)))
    lcu_circuit.append(select_circuit, list(range(total_qubits)))

    # Step 3: Inverse state preparation
    lcu_circuit.append(prepare_circuit.inverse(), list(reversed(range(num_ancillas))))

    return lcu_circuit