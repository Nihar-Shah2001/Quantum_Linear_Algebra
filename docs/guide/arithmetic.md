# Integer arithmetic

qla has two reversible adders, from [Vedral, Barenco and Ekert (1996)](../references.md). They return ordinary Qiskit circuits, not block encodings.

| Function | Maps | Inputs |
|---|---|---|
| {func}`~qla.adder_circ` | $\lvert a \rangle \lvert b \rangle \to \lvert a \rangle \lvert a + b \rangle$ | $n$-bit $a$ and $b$ |
| {func}`~qla.adder_mod_circ` | $\lvert a \rangle \lvert b \rangle \to \lvert a \rangle \lvert (a + b) \bmod N \rangle$ | $0 \le a, b < N$ |

## Adding two numbers

`adder_circ(n)` uses $3n + 1$ qubits: $n$ carry qubits, then $a$ on $n$ qubits, then $b$ on $n + 1$ qubits, one more to hold the sum. Both numbers have their most significant bit first.

To compute 2 + 3 with $n = 2$, set $a = 10$ and $b = 011$ in binary:

```{doctest}
>>> from qiskit import QuantumCircuit
>>> from qiskit.quantum_info import Statevector
>>> import qla
>>> n = 2
>>> circuit = QuantumCircuit(3 * n + 1)
>>> for qubit, bit in enumerate("10" + "011", start=n):
...     if bit == "1":
...         _ = circuit.x(qubit)
>>> _ = circuit.append(qla.adder_circ(n), circuit.qubits)
>>> outcome = Statevector(circuit).sample_memory(1)[0][::-1]
>>> print(int(outcome[n : 2 * n], 2), int(outcome[2 * n :], 2))
2 5
```

`[::-1]` is needed because Qiskit prints the highest-numbered qubit first. The register $a$ still holds 2, and $b$ now holds the sum.

## Adding modulo N

`adder_mod_circ(N)` chooses the register size for you: $n = \lceil \log_2 N \rceil + 1$ bits. Its named registers are the easiest way to find the qubits:

```{doctest}
>>> adder = qla.adder_mod_circ(5)
>>> [(register.name, register.size) for register in adder.qregs]
[('c', 4), ('a', 4), ('b', 5), ('N', 4), ('t', 1)]
```

Registers `c`, `N` and `t` are work space. They must start in $|0\rangle$ and are returned to $|0\rangle$, so you can reuse them or apply the circuit again. The result is only correct when both inputs are less than $N$.

The [`examples/` folder](https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/tree/main/examples) has complete scripts for both adders.
