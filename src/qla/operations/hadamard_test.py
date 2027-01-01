"""Hadamard test."""

from qiskit import QuantumCircuit

from qla._circuits import as_gate
from qla.block_encoding import BlockEncoding


def hadamard_test(unitary: BlockEncoding) -> BlockEncoding:
    """Build the Hadamard test of a block encoding's unitary U.

    With the other qubits prepared in ``|psi>``, measuring the first qubit gives 0
    with probability ``(1 + Re<psi|U|psi>) / 2``. For an encoded matrix A and
    ``|psi> = |0>|phi>``, ``<psi|U|psi> = <phi|A|phi> / alpha``.

    Args:
        unitary: The block encoding whose unitary is tested.

    Returns:
        The test circuit, with the new ancilla as its first qubit. The alpha and
        error are copied from the input so the measured value can be rescaled; they
        do not mean that the test circuit is itself a block encoding of A.

    Raises:
        TypeError: If unitary is not a BlockEncoding.
        qiskit.exceptions.QiskitError: If its circuit contains an operation that
            is not unitary, such as a measurement.

    Example:
        >>> from qiskit import QuantumCircuit
        >>> import qla
        >>> u = qla.block_encoding.unitary(QuantumCircuit(1))
        >>> qla.hadamard_test(u).ancillas
        1
    """
    if not isinstance(unitary, BlockEncoding):
        msg = "unitary must be a BlockEncoding."
        raise TypeError(msg)

    circuit = QuantumCircuit(unitary.circuit.num_qubits + 1, name="Hadamard Test")
    circuit.h(0)
    controlled = as_gate(unitary.circuit).control(1, annotated=False)
    circuit.append(controlled, circuit.qubits)
    circuit.h(0)
    return BlockEncoding(
        circuit,
        alpha=unitary.alpha,
        ancillas=unitary.ancillas + 1,
        error=unitary.error,
    )
