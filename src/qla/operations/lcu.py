"""Linear combination of unitaries (LCU)."""

import numpy as np
import numpy.typing as npt
from qiskit import QuantumCircuit
from qiskit.circuit.library import StatePreparation

from qla._circuits import as_gate
from qla.block_encoding import BlockEncoding

from ._lcu_validation import check_coefficients, check_encodings


def lcu(
    unitaries: list[BlockEncoding], coefficients: npt.NDArray[np.number]
) -> BlockEncoding:
    """Block-encode the linear combination ``sum_i c_i A_i`` of block-encoded matrices.

    Uses PREPARE, SELECT, PREPARE-dagger. PREPARE loads ``sqrt(|c_i|)``, and the phase
    of each c_i is applied in SELECT, so any real or complex coefficients are allowed.

    Args:
        unitaries: Block encodings of the A_i. They must all have the same number of
            qubits, number of ancillas, alpha and error.
        coefficients: The c_i, as a 1D array of the same length.

    Returns:
        A block encoding with alpha and error equal to those of the inputs times
        ``sum_i |c_i|``, and ceil(log2(k)) more ancillas for k terms.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If the arguments are inconsistent or the coefficients are all
            zero.
        qiskit.exceptions.QiskitError: If a term contains an operation that is not
            unitary, such as a measurement.

    Example:
        >>> import numpy as np
        >>> from qiskit import QuantumCircuit
        >>> import qla
        >>> x, z = QuantumCircuit(1), QuantumCircuit(1)
        >>> _ = x.x(0), z.z(0)
        >>> encodings = [qla.block_encoding.unitary(u) for u in (x, z)]
        >>> qla.lcu(encodings, np.array([0.5, -0.5]))
        BlockEncoding(alpha=1.0, ancillas=1, error=0.0)
    """
    check_coefficients(coefficients)
    check_encodings(unitaries, len(coefficients))

    magnitudes = np.abs(coefficients)
    norm = float(magnitudes.sum())
    phases = np.angle(coefficients)
    select_qubits = (len(unitaries) - 1).bit_length()

    circuit = QuantumCircuit(
        select_qubits + unitaries[0].circuit.num_qubits, name="LCU"
    )
    select = QuantumCircuit(circuit.num_qubits, name="SELECT")
    for i, (encoding, phase) in enumerate(zip(unitaries, phases, strict=True)):
        term = encoding.circuit.copy(name=f"U_{i}")
        term.global_phase += float(phase)
        gate = as_gate(term)
        if select_qubits:
            # The index is stored with its most significant bit on qubit 0.
            state = format(i, f"0{select_qubits}b")[::-1]
            gate = gate.control(select_qubits, ctrl_state=state, annotated=False)
        select.append(gate, select.qubits)

    if select_qubits:
        amplitudes = np.zeros(2**select_qubits)
        amplitudes[: len(magnitudes)] = np.sqrt(magnitudes / norm)
        prepare = StatePreparation(amplitudes)
        index_qubits = circuit.qubits[:select_qubits][::-1]
        circuit.append(prepare, index_qubits)
        circuit.append(select.to_gate(), circuit.qubits)
        circuit.append(prepare.inverse(), index_qubits)
    else:
        circuit.append(select.to_gate(), circuit.qubits)

    return BlockEncoding(
        circuit,
        alpha=norm * unitaries[0].alpha,
        ancillas=select_qubits + unitaries[0].ancillas,
        error=norm * unitaries[0].error,
    )
