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

    Uses PREPARE, SELECT, PREPARE-dagger. PREPARE loads ``sqrt(|c_i| alpha_i)``, up to
    normalisation, and the phase of each c_i is applied in SELECT. Any real or complex
    coefficients are allowed, and every term can have its own alpha, ancillas and error.

    Args:
        unitaries: Block encodings of the A_i. The matrices must all have the same size.
        coefficients: The c_i, as a 1D array of the same length.

    Returns:
        A block encoding with alpha = ``sum_i |c_i| alpha_i`` and error =
        ``sum_i |c_i| error_i``. For k terms, its ancillas are ceil(log2(k)) qubits
        that select the term, followed by as many as the term with the most needs.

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
    # Each circuit contains A_i / alpha_i, so its weight in the sum is |c_i| alpha_i.
    weights = magnitudes * np.array([encoding.alpha for encoding in unitaries])
    alpha = float(weights.sum())
    phases = np.angle(coefficients)
    select_qubits = (len(unitaries) - 1).bit_length()
    term_ancillas = max(encoding.ancillas for encoding in unitaries)
    ancillas = select_qubits + term_ancillas
    size = unitaries[0].circuit.num_qubits - unitaries[0].ancillas

    circuit = QuantumCircuit(ancillas + size, name="LCU")
    select = QuantumCircuit(circuit.num_qubits, name="SELECT")
    for i, (encoding, phase) in enumerate(zip(unitaries, phases, strict=True)):
        term = encoding.circuit.copy(name=f"U_{i}")
        term.global_phase += float(phase)
        gate = as_gate(term)
        if select_qubits:
            # The index is stored with its most significant bit on qubit 0.
            state = format(i, f"0{select_qubits}b")[::-1]
            gate = gate.control(select_qubits, ctrl_state=state, annotated=False)
        # A term that needs fewer ancillas than others leaves the rest in |0>.
        used = select_qubits + encoding.ancillas
        select.append(gate, [*select.qubits[:used], *select.qubits[ancillas:]])

    if select_qubits:
        amplitudes = np.zeros(2**select_qubits)
        amplitudes[: len(weights)] = np.sqrt(weights / alpha)
        prepare = StatePreparation(amplitudes)
        index_qubits = circuit.qubits[:select_qubits][::-1]
        circuit.append(prepare, index_qubits)
        circuit.append(select.to_gate(), circuit.qubits)
        circuit.append(prepare.inverse(), index_qubits)
    else:
        circuit.append(select.to_gate(), circuit.qubits)

    return BlockEncoding(
        circuit,
        alpha=alpha,
        ancillas=ancillas,
        error=float(magnitudes @ np.array([encoding.error for encoding in unitaries])),
    )
