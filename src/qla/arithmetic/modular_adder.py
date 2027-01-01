"""Modular adder."""

from qiskit import QuantumCircuit, QuantumRegister

from qla._validation import positive_int

from ._gates import modular_adder


def adder_mod_circ(N: int) -> QuantumCircuit:
    """Build the modular adder ``|a>|b> -> |a>|(a+b) mod N>`` for 0 <= a, b < N.

    Follows V. Vedral, A. Barenco and A. Ekert, "Quantum networks for elementary
    arithmetic operations", Phys. Rev. A 54(1), 147 (1996).

    Args:
        N: The modulus.

    Returns:
        A circuit on 4n + 2 qubits, where n = ceil(log2(N)) + 1. In order, the
        registers are c (n qubits), a (n), b (n + 1), N (n) and t (1). Registers a
        and b have their most significant bit first. Registers c, N and t are work
        qubits that start and end in ``|0>``.

    Raises:
        TypeError: If N is not an integer.
        ValueError: If N is less than 1.

    Example:
        >>> import qla
        >>> qla.adder_mod_circ(5).num_qubits
        18
    """
    modulus = positive_int(N, "N")
    n = (modulus - 1).bit_length() + 1
    c = QuantumRegister(n, name="c")
    a = QuantumRegister(n, name="a")
    b = QuantumRegister(n + 1, name="b")
    n_reg = QuantumRegister(n, name="N")
    t = QuantumRegister(1, name="t")
    circuit = QuantumCircuit(c, a, b, n_reg, t, name=f"ADDER_MOD_{modulus}")
    circuit.append(
        modular_adder(modulus, n), [*c, *reversed(a), *reversed(b), *n_reg, *t]
    )
    return circuit
