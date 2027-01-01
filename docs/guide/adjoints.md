# Adjoints

{func}`~qla.adjoint` encodes the conjugate transpose $A^\dagger$ of a block-encoded matrix. It inverts the circuit, and the top-left block of $U^\dagger$ is $A^\dagger / \alpha$. The scale, the ancillas and the error stay the same:

```{doctest}
>>> import numpy as np
>>> from qiskit.quantum_info import Operator
>>> import qla
>>> def read(encoding):
...     unitary = Operator(encoding.circuit.reverse_bits()).data
...     return encoding.alpha * unitary[:4, :4].real
>>> a = qla.banded_circulant(2, np.array([0.3, 0.5, 0.2]), is_tridiag=True)
>>> a_dagger = qla.adjoint(a)
>>> a_dagger
BlockEncoding(alpha=4, ancillas=3, error=0.0)
>>> print(read(a_dagger).round(3) + 0.0)
[[0.5 0.3 0.  0. ]
 [0.2 0.5 0.3 0. ]
 [0.  0.2 0.5 0.3]
 [0.  0.  0.2 0.5]]
```

The circuit must not contain measurements or resets, because they cannot be inverted.

## Example: the normal matrix

Least-squares problems use $A^\dagger A$. Combine `adjoint` with a [product](products.md):

```{eval-rst}
.. plot::

   import numpy as np
   import qla

   a = qla.banded_circulant(2, np.array([0.3, 0.5, 0.2]), is_tridiag=True)
   qla.mat_mul(qla.adjoint(a), a).circuit.draw("mpl")
```

```{doctest}
>>> normal = qla.mat_mul(a_dagger, a)
>>> bool(np.allclose(read(normal), read(a).T @ read(a)))
True
```

## Example: the Hermitian part

Many algorithms need a Hermitian matrix. An encoding and its adjoint always have the same properties, so [`lcu`](lcu.md) can add them to give $(A + A^\dagger)/2$:

```{doctest}
>>> hermitian = qla.lcu([a, a_dagger], np.array([0.5, 0.5]))
>>> hermitian
BlockEncoding(alpha=4.0, ancillas=4, error=0.0)
>>> print(read(hermitian).round(3) + 0.0)
[[0.5  0.25 0.   0.  ]
 [0.25 0.5  0.25 0.  ]
 [0.   0.25 0.5  0.25]
 [0.   0.   0.25 0.5 ]]
```
