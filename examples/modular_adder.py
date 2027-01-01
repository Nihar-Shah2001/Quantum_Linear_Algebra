"""Add two random numbers modulo N on a simulated quantum computer."""

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

import qla


def main() -> None:
    """Build, draw and simulate the modular adder.

    Raises:
        RuntimeError: If the simulated sum is wrong.
    """
    rng = np.random.default_rng()
    modulus = int(rng.integers(1, 15))
    a, b = (int(value) for value in rng.integers(0, modulus, size=2))

    adder = qla.adder_mod_circ(modulus)
    registers = {register.name: register for register in adder.qregs}
    n = len(registers["a"])

    # Registers a and b hold their most significant bit first.
    circuit = QuantumCircuit(*adder.qregs)
    for register, bits in (("a", f"{a:0{n}b}"), ("b", f"{b:0{n + 1}b}")):
        for qubit, bit in zip(registers[register], bits, strict=True):
            if bit == "1":
                circuit.x(qubit)
    circuit.append(adder, circuit.qubits)
    circuit.measure_all()
    circuit.draw("mpl").savefig("adder_mod.png")

    backend = AerSimulator()
    counts = backend.run(transpile(circuit, backend), shots=1).result().get_counts()
    outcome = next(iter(counts))[::-1]
    result = int(outcome[2 * n : 3 * n + 1], 2)
    print(f"({a} + {b}) mod {modulus} = {result}")
    if result != (a + b) % modulus:
        msg = f"expected {(a + b) % modulus}"
        raise RuntimeError(msg)


if __name__ == "__main__":
    main()
