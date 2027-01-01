"""Encode the normal matrix A†A of a random tridiagonal matrix A."""

import numpy as np
from qiskit.quantum_info import Operator

import qla


def main() -> None:
    """Build, draw and check the product of A† and A."""
    m = 3
    dim = 2**m
    sub, diagonal, sup = np.random.default_rng().random(3)
    encoding = qla.banded_circulant(m, np.array([sub, diagonal, sup]), is_tridiag=True)
    normal = qla.mat_mul(qla.adjoint(encoding), encoding)
    print(normal)
    normal.circuit.draw("mpl").savefig("adjoint_circuit.png")

    unitary = Operator(normal.circuit.reverse_bits()).data
    encoded = normal.alpha * unitary[:dim, :dim].real
    print("Encoded matrix:", encoded.round(6), sep="\n")

    matrix = (
        np.diag([diagonal] * dim)
        + np.diag([sub] * (dim - 1), k=-1)
        + np.diag([sup] * (dim - 1), k=1)
    )
    np.testing.assert_allclose(encoded, matrix.T @ matrix, atol=1e-7)


if __name__ == "__main__":
    main()
