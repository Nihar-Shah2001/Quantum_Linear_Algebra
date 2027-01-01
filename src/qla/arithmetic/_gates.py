"""Building blocks of the adders of Vedral, Barenco and Ekert (1996).

Inside this module registers are little-endian: index 0 is the least significant bit.
"""

from qiskit import QuantumCircuit, QuantumRegister
from qiskit.circuit import Gate


def sum_gate() -> Gate:
    """Return |c>|a>|b> -> |c>|a>|a xor b xor c>."""
    circuit = QuantumCircuit(3, name="SUM")
    circuit.cx(1, 2)
    circuit.cx(0, 2)
    return circuit.to_gate()


def carry_gate() -> Gate:
    """Return the gate that computes the carry of c + a + b into the last qubit."""
    circuit = QuantumCircuit(4, name="CARRY")
    circuit.ccx(1, 2, 3)
    circuit.cx(1, 2)
    circuit.ccx(0, 2, 3)
    return circuit.to_gate()


def ripple_adder(n: int) -> Gate:
    """Return |0>|a>|b> -> |0>|a>|a+b> for n-bit a and (n+1)-bit b."""
    c = QuantumRegister(n, name="c")
    a = QuantumRegister(n, name="a")
    b = QuantumRegister(n + 1, name="b")
    circuit = QuantumCircuit(c, a, b, name="ADDER")

    carry_out = [*c[1:], b[n]]
    for i in range(n):
        circuit.append(carry_gate(), [c[i], a[i], b[i], carry_out[i]])
    circuit.cx(a[n - 1], b[n - 1])
    circuit.append(sum_gate(), [c[n - 1], a[n - 1], b[n - 1]])
    for i in reversed(range(n - 1)):
        circuit.append(carry_gate().inverse(), [c[i], a[i], b[i], carry_out[i]])
        circuit.append(sum_gate(), [c[i], a[i], b[i]])
    return circuit.to_gate()


def modular_adder(modulus: int, n: int) -> Gate:
    """Return |a>|b> -> |a>|(a+b) mod modulus> for a, b < modulus.

    Args:
        modulus: The modulus, which must be less than 2**n.
        n: Number of bits of a. The qubits are c (n), a (n), b (n + 1), N (n) and
            t (1); c, N and t start and end in |0>.
    """
    c = QuantumRegister(n, name="c")
    a = QuantumRegister(n, name="a")
    b = QuantumRegister(n + 1, name="b")
    n_reg = QuantumRegister(n, name="N")
    t = QuantumRegister(1, name="t")
    circuit = QuantumCircuit(c, a, b, n_reg, t, name=f"ADDER_MOD_{modulus}")

    add = ripple_adder(n)
    subtract = add.inverse()
    operands = [*c, *a, *b]
    set_bits = [i for i in range(n) if modulus >> i & 1]

    circuit.x([n_reg[i] for i in set_bits])

    # b = a + b - N, whose top bit is set exactly when a + b < N.
    circuit.append(add, operands)
    circuit.swap(a, n_reg)
    circuit.append(subtract, operands)

    # t = 1 when a + b >= N. Register a holds N here: clear it in that case, so that
    # the addition restores N only when the subtraction went negative.
    circuit.x(b[n])
    circuit.cx(b[n], t[0])
    circuit.x(b[n])
    for i in set_bits:
        circuit.cx(t[0], a[i])
    circuit.append(add, operands)
    for i in set_bits:
        circuit.cx(t[0], a[i])
    circuit.swap(a, n_reg)

    # Uncompute t: (a + b) mod N >= a exactly when t = 0.
    circuit.append(subtract, operands)
    circuit.cx(b[n], t[0])
    circuit.append(add, operands)

    circuit.x([n_reg[i] for i in set_bits])
    return circuit.to_gate()
