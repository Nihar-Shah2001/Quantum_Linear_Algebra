"""Circuit helpers shared by the subpackages."""

from qiskit import QuantumCircuit
from qiskit.circuit import Gate


def as_gate(circuit: QuantumCircuit) -> Gate:
    """Convert a circuit to a gate, including any circuits nested inside it.

    QuantumCircuit.to_gate rejects circuits that other circuits were appended to,
    because those are stored as plain instructions, which cannot be controlled.
    """
    converted = circuit.copy_empty_like()
    for instruction in circuit.data:
        operation = instruction.operation
        if not isinstance(operation, Gate) and operation.definition is not None:
            operation = as_gate(operation.definition)
        converted.append(operation, instruction.qubits)
    return converted.to_gate()
