"""Multiply two block-encoded tridiagonal matrices."""

import numpy as np
from qiskit.quantum_info import Operator

import qla


def main() -> None:
    """Build, draw and check the product."""
    m = 3
    dim = 2**m
    factors = np.random.default_rng().random((2, 3))
    encodings = [qla.banded_circulant(m, arr, is_tridiag=True) for arr in factors]
    product = qla.mat_mul(*encodings)
    print(product)
    product.circuit.draw("mpl").savefig("mat_mul_circuit.png")

    unitary = Operator(product.circuit.reverse_bits()).data
    encoded = product.alpha * unitary[:dim, :dim].real
    print("Encoded matrix:", encoded.round(6), sep="\n")

    left, right = (
        np.diag([main] * dim)
        + np.diag([sub] * (dim - 1), k=-1)
        + np.diag([sup] * (dim - 1), k=1)
        for sub, main, sup in factors
    )
    np.testing.assert_allclose(encoded, left @ right, atol=1e-9)


if __name__ == "__main__":
    main()
