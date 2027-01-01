"""Block-encode a circulant matrix and read it back from the circuit."""

import numpy as np
from qiskit.quantum_info import Operator

import qla


def main() -> None:
    """Build, draw and check the block encoding."""
    m = 2
    beta, main_diagonal, gamma = arr = np.random.default_rng().random(3)
    encoding = qla.banded_circulant(m, arr)
    print(encoding)
    encoding.circuit.draw("mpl").savefig("block_encoding_circuit.png")

    # Reversing the qubits makes the ancillas the most significant bits, which puts
    # the encoded matrix in the top-left corner.
    dim = 2**m
    unitary = Operator(encoding.circuit.reverse_bits()).data
    encoded = encoding.alpha * unitary[:dim, :dim].real
    print("Encoded matrix:", encoded.round(6), sep="\n")

    identity = np.eye(dim)
    expected = (
        main_diagonal * identity
        + beta * np.roll(identity, 1, axis=0)
        + gamma * np.roll(identity, -1, axis=0)
    )
    np.testing.assert_allclose(encoded, expected, atol=1e-9)


if __name__ == "__main__":
    main()
