"""Ripple-carry adder."""

from qiskit import QuantumCircuit, QuantumRegister

from qla._validation import positive_int

from ._gates import ripple_adder


def adder_circ(n: int) -> QuantumCircuit:
    """Build the adder ``|a>|b> -> |a>|a+b>``.

    Follows V. Vedral, A. Barenco and A. Ekert, "Quantum networks for elementary
    arithmetic operations", Phys. Rev. A 54(1), 147 (1996).

    Args:
        n: Number of bits of each input.

    Returns:
        A circuit on 3n + 1 qubits. In order, they are n carry qubits that start and
        end in ``|0>``, then a (n qubits), then b (n + 1 qubits, to hold the sum).
        Registers a and b have their most significant bit first.

    Raises:
        TypeError: If n is not an integer.
        ValueError: If n is less than 1.

    Example:
        >>> import qla
        >>> qla.adder_circ(4).num_qubits
        13
    """
    n = positive_int(n, "n")
    c = QuantumRegister(n, name="ancillas")
    a = QuantumRegister(n, name="a")
    b = QuantumRegister(n + 1, name="b")
    circuit = QuantumCircuit(c, a, b, name=f"ADDER_{n}")
    circuit.append(ripple_adder(n), [*c, *reversed(a), *reversed(b)])
    return circuit
