"""Circuit helpers shared by the subpackages."""

from qiskit import QuantumCircuit
from qiskit.circuit import Gate
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Operator


def as_gate(circuit: QuantumCircuit) -> Gate:
    """Convert a unitary circuit to a gate, including any circuits nested inside it.

    QuantumCircuit.to_gate rejects everything that is not a Gate. That includes
    circuits appended to other circuits, barriers and annotated operations.

    Args:
        circuit: The circuit to convert. It is not modified.

    Returns:
        A gate with the same unitary, including the global phase. Barriers are dropped.

    Raises:
        QiskitError: If the circuit contains an operation that is not unitary.
    """
    converted = circuit.copy_empty_like()
    for instruction in circuit.data:
        operation = instruction.operation
        if operation.name == "barrier":
            continue
        if not isinstance(operation, Gate):
            definition = getattr(operation, "definition", None)
            operation = (
                UnitaryGate(Operator(operation))
                if definition is None
                else as_gate(definition)
            )
        converted.append(operation, instruction.qubits)
    return converted.to_gate()
