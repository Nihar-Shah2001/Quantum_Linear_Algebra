# Tensor products

{func}`~qla.tensor` encodes the tensor product $A \otimes B$, also called the Kronecker product. The matrices can have different sizes. Their circuits act on separate qubits, so they run in parallel:

```{eval-rst}
.. plot::

   import numpy as np
   import qla

   a = qla.banded_circulant(1, np.array([0.3, 0.5, 0.2]))
   b = qla.banded_circulant(2, np.array([0.1, 0.4, 0.6]))
   qla.tensor(a, b).circuit.draw("mpl")
```

The qubits are, in order, the ancillas of $A$, the ancillas of $B$, the matrix qubits of $A$ and the matrix qubits of $B$. With the most significant bit first, this gives the same matrix as {func}`numpy.kron`:

```{doctest}
>>> import numpy as np
>>> from qiskit.quantum_info import Operator
>>> import qla
>>> def read(encoding):
...     dim = 2 ** (encoding.circuit.num_qubits - encoding.ancillas)
...     unitary = Operator(encoding.circuit.reverse_bits()).data
...     return encoding.alpha * unitary[:dim, :dim].real
>>> a = qla.banded_circulant(1, np.array([0.3, 0.5, 0.2]))
>>> b = qla.banded_circulant(2, np.array([0.1, 0.4, 0.6]))
>>> ab = qla.tensor(a, b)
>>> ab
BlockEncoding(alpha=16, ancillas=6, error=0.0)
>>> bool(np.allclose(read(ab), np.kron(read(a), read(b))))
True
```

## Example: a two-dimensional Laplacian

On a square grid, the discrete Laplacian is $L \otimes I + I \otimes L$, where $L$ is the one-dimensional one. The identity is an empty circuit, which needs no ancillas and has `alpha = 1`. Both terms therefore have the same properties, and [`lcu`](lcu.md) can add them:

```{doctest}
>>> from qiskit import QuantumCircuit
>>> laplacian = qla.banded_circulant(2, np.array([-1, 2, -1]), is_tridiag=True)
>>> identity = qla.unitary(QuantumCircuit(2))
>>> terms = [qla.tensor(laplacian, identity), qla.tensor(identity, laplacian)]
>>> grid = qla.lcu(terms, np.array([1.0, 1.0]))
>>> grid
BlockEncoding(alpha=8.0, ancillas=4, error=0.0)
>>> one, eye = read(laplacian), np.eye(4)
>>> bool(np.allclose(read(grid), np.kron(one, eye) + np.kron(eye, one)))
True
```

## Cost

As for [products](products.md#cost), the normalisations multiply and the ancillas add up. A tensor product with an identity costs nothing extra.
