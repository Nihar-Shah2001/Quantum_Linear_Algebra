# Matrix products

{func}`~qla.mat_mul` encodes the product $AB$ of two block-encoded matrices on the same number of qubits. Each factor keeps its own ancillas, and the circuit applies $B$ first:

```{eval-rst}
.. plot::

   import numpy as np
   import qla

   a = qla.banded_circulant(2, np.array([0.3, 0.5, 0.2]))
   b = qla.banded_circulant(2, np.array([0.1, 0.4, 0.6]))
   qla.mat_mul(a, b).circuit.draw("mpl")
```

The order matters, as it does for ordinary matrices:

```{doctest}
>>> import numpy as np
>>> from qiskit.quantum_info import Operator
>>> import qla
>>> def read(encoding):
...     unitary = Operator(encoding.circuit.reverse_bits()).data
...     return encoding.alpha * unitary[:4, :4].real
>>> a = qla.banded_circulant(2, np.array([0.3, 0.5, 0.2]), is_tridiag=True)
>>> b = qla.banded_circulant(2, np.array([0.1, 0.4, 0.6]), is_tridiag=True)
>>> ab = qla.mat_mul(a, b)
>>> bool(np.allclose(read(ab), read(a) @ read(b)))
True
>>> bool(np.allclose(read(ab), read(b) @ read(a)))
False
```

## Cost

The normalisations multiply and the ancillas add up. Here each factor has `alpha = 4` and 3 ancillas:

```{doctest}
>>> ab
BlockEncoding(alpha=16, ancillas=6, error=0.0)
```

A product of $k$ such factors has `alpha` $= 4^k$, and its [success probability](../concepts.md#applying-the-matrix-to-a-state) falls as $16^{-k}$ for factors whose norm is close to 1.
