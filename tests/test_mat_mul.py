import numpy as np

import qla

from .helpers import encoded_matrix, tridiagonal


def test_mat_mul_encodes_product_of_block_encodings():
    m = 3
    arr1 = np.array([0.3, 0.5, 0.2])
    arr2 = np.array([0.1, 0.4, 0.6])
    a = qla.block_encoding.banded_circulant(m, arr1, is_tridiag=True, alpha=1)
    b = qla.block_encoding.banded_circulant(m, arr2, is_tridiag=True, alpha=1)

    c = qla.mat_mul(a, b)

    assert c.alpha == a.alpha * b.alpha
    assert c.ancillas == a.ancillas + b.ancillas
    assert np.allclose(encoded_matrix(c, m), tridiagonal(arr1, m) @ tridiagonal(arr2, m), atol=1e-9)
