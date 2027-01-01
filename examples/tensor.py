"""Encode a discrete Laplacian on a two-dimensional grid with random spacings."""

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

import qla


def main() -> None:
    """Build, draw and check a weighted sum of two tensor products."""
    m = 2
    dim = 2**m
    weights = 1 / np.random.default_rng().uniform(0.5, 1, size=2) ** 2
    laplacian = qla.banded_circulant(m, np.array([-1, 2, -1]), is_tridiag=True)
    identity = qla.unitary(QuantumCircuit(m))
    terms = [qla.tensor(laplacian, identity), qla.tensor(identity, laplacian)]
    grid = qla.lcu(terms, weights)
    print(grid)
    terms[0].circuit.draw("mpl").savefig("tensor_circuit.png")

    unitary = Operator(grid.circuit.reverse_bits()).data
    encoded = grid.alpha * unitary[: dim**2, : dim**2].real
    print("Encoded matrix:", encoded.round(3), sep="\n")

    eye = np.eye(dim)
    matrix = 2 * eye - np.eye(dim, k=1) - np.eye(dim, k=-1)
    expected = weights[0] * np.kron(matrix, eye) + weights[1] * np.kron(eye, matrix)
    np.testing.assert_allclose(encoded, expected, atol=1e-7)


if __name__ == "__main__":
    main()
