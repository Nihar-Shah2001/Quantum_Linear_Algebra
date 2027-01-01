"""Independent reference implementations that the tests compare qla against."""

from collections.abc import Sequence

import numpy as np
import numpy.typing as npt
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

from qla import BlockEncoding

Matrix = npt.NDArray[np.complex128]

# A flattened gate: its name and the circuit-level indices of its qubits.
ClassicalGate = tuple[str, tuple[int, ...]]


def circuit_matrix(circuit: QuantumCircuit) -> Matrix:
    """Return the unitary of a circuit, with qubit 0 as the most significant bit."""
    return np.asarray(Operator(circuit.reverse_bits()).data, dtype=np.complex128)


def encoded_matrix(encoding: BlockEncoding) -> Matrix:
    """Return alpha times the block selected by all ancillas being |0>.

    Ancillas are the first qubits of every qla circuit, hence the most significant
    bits here, so the block is the top-left corner of the unitary.
    """
    dim = 2 ** (encoding.circuit.num_qubits - encoding.ancillas)
    block: Matrix = encoding.alpha * circuit_matrix(encoding.circuit)[:dim, :dim]
    return block


def banded(
    arr: npt.NDArray[np.float64], m: int, *, periodic: bool
) -> npt.NDArray[np.float64]:
    """Return the 2^m x 2^m matrix with arr = [sub, main, super] diagonals."""
    dim = 2**m
    matrix = np.zeros((dim, dim))
    for col in range(dim):
        for offset, value in ((1, arr[0]), (0, arr[1]), (-1, arr[2])):
            row = col + offset
            if periodic or 0 <= row < dim:
                matrix[row % dim, col] += value
    return matrix


def flatten(circuit: QuantumCircuit) -> list[ClassicalGate]:
    """Return a reversible circuit as a flat list of X, CX, CCX and SWAP gates."""
    gates: list[ClassicalGate] = []
    for instruction in circuit.data:
        qubits = tuple(circuit.find_bit(q).index for q in instruction.qubits)
        name = instruction.operation.name
        if name in {"x", "cx", "ccx", "swap"}:
            gates.append((name, qubits))
        else:
            gates.extend(
                (inner_name, tuple(qubits[i] for i in inner))
                for inner_name, inner in flatten(instruction.operation.definition)
            )
    return gates


def run_classically(gates: list[ClassicalGate], bits: Sequence[int]) -> list[int]:
    """Return the basis state that flattened gates map the given basis state to."""
    state = list(bits)
    for name, qubits in gates:
        if name == "swap":
            i, j = qubits
            state[i], state[j] = state[j], state[i]
        else:
            *controls, target = qubits
            state[target] ^= all(state[c] for c in controls)
    return state


def to_bits(value: int, width: int) -> list[int]:
    """Return the bits of value, most significant first."""
    return [int(bit) for bit in format(value, f"0{width}b")]
