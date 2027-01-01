"""Combine random unitaries with complex coefficients using LCU."""

import numpy as np
from qiskit.circuit.random import random_circuit
from qiskit.quantum_info import Operator

import qla


def main() -> None:
    """Build, draw and check the linear combination and its Hadamard test."""
    terms, m = 3, 2
    rng = np.random.default_rng()
    coefficients = rng.normal(size=terms) + 1j * rng.normal(size=terms)
    circuits = [random_circuit(m, 2) for _ in range(terms)]

    encoding = qla.lcu([qla.unitary(c) for c in circuits], coefficients)
    print(encoding)

    dim = 2**m
    unitary = Operator(encoding.circuit.reverse_bits()).data
    encoded = encoding.alpha * unitary[:dim, :dim]
    print("Encoded matrix:", encoded.round(6), sep="\n")
    expected = sum(
        c * Operator(u.reverse_bits()).data
        for c, u in zip(coefficients, circuits, strict=True)
    )
    np.testing.assert_allclose(encoded, expected, atol=1e-7)

    test = qla.hadamard_test(encoding)
    print("Hadamard test:", test)
    test.circuit.draw("mpl").savefig("lcu_circuit.png")


if __name__ == "__main__":
    main()
