"""
lcu.py
======

Implementation of Linear Combination of Unitaries (LCU) method.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import StatePreparation, UnitaryGate
from .utils import _normalize_coefficients, _validate_inputs, _process_unitaries
from qla.block_encoding.block_encoding import BlockEncoding

def lcu(
    unitaries: list[BlockEncoding],
    coefficients: np.ndarray
) -> BlockEncoding:
    """
    Construct a BlockEncoding object representing the Linear Combination of Unitaries (LCU)
    of the given block encodings.

    Args:
        unitaries (list):
            (list) BlockEncoding: List of BlockEncoding objects.
        coefficients (list):
            A numpy array of real or complex coefficients, same length as `unitaries`.

    Returns:
        BlockEncoding: A new BlockEncoding object for the LCU.
    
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
    # Step 1: Validate inputs
    _validate_inputs(unitaries, coefficients)
    processed_unitaries = _process_unitaries(unitaries)

    # Step 2: Normalize coefficients for probabilistic interpretation
    normalized_coeffs = _normalize_coefficients(coefficients)
    lcu = BlockEncoding()

    ancillas = int(np.ceil(np.log2(len(processed_unitaries))))
    num_qubits = int(np.log2(processed_unitaries[0].shape[0]))
    total_qubits = ancillas + num_qubits
    
    lcu_circuit = QuantumCircuit(total_qubits, name="LCU")

    # Step 1: Prepare Oracle
    prepare_circuit = StatePreparation(np.sqrt(normalized_coeffs))
    lcu_circuit.append(prepare_circuit, list(reversed(range(ancillas))))

    # Step 2: Select Oracle
    select_circuit = QuantumCircuit(total_qubits, name="SELECT")
    for i, U in enumerate(processed_unitaries):
        # Create controlled unitary with proper control state formatting
        ctrl_state = format(i, f'0{ancillas}b')[::-1]  # Ensure proper bit width
        controlled_u = UnitaryGate(U, label=f'U_{i}').control(
            ancillas,
            ctrl_state=ctrl_state
            )
            # Apply to all qubits (ancilla qubits as controls, system qubits as targets)
        select_circuit.append(controlled_u, list(range(total_qubits)))
    select_gate = select_circuit.to_gate(label="SELECT")
    lcu_circuit.append(select_gate, list(range(total_qubits)))

    # Step 3: Inverse state preparation
    lcu_circuit.append(prepare_circuit.inverse(), list(reversed(range(ancillas))))
    
    # Step 4: Set additional properties
    lcu._circuit = lcu_circuit
    lcu._alpha = np.sum(np.abs(coefficients))  # Normalization factor
    lcu._ancillas = ancillas + unitaries[0].ancillas
    lcu._error = unitaries[0].alpha * lcu.alpha * unitaries[0].error  # Assuming all errors are the same
    
    return lcu