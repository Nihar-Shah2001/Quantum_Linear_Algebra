"""Add two random numbers on a simulated quantum computer."""

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

import qla


def main() -> None:
    """Build, draw and simulate the adder.

    Raises:
        RuntimeError: If the simulated sum is wrong.
    """
    rng = np.random.default_rng()
    a, b = (int(value) for value in rng.integers(0, 30, size=2))
    n = max(a, b, 1).bit_length()

    # The qubits are: n carry qubits, then a, then b, most significant bit first.
    circuit = QuantumCircuit(3 * n + 1, n + 1)
    for qubit, bit in enumerate(f"{a:0{n}b}{b:0{n + 1}b}", start=n):
        if bit == "1":
            circuit.x(qubit)
    circuit.append(qla.adder_circ(n), range(3 * n + 1))
    # Qiskit prints classical bit 0 last, so measure the lowest bit into bit 0.
    circuit.measure(range(3 * n, 2 * n - 1, -1), range(n + 1))
    circuit.draw("mpl").savefig("adder_circuit.png")

    backend = AerSimulator()
    counts = backend.run(transpile(circuit, backend), shots=1).result().get_counts()
    result = int(next(iter(counts)), 2)
    print(f"{a} + {b} = {result}")
    if result != a + b:
        msg = f"expected {a + b}"
        raise RuntimeError(msg)


if __name__ == "__main__":
    main()
