# qla: quantum linear algebra for Qiskit

qla builds **block encodings**: quantum circuits that contain a matrix you choose, so that a quantum computer can apply it to a state. You construct encodings of simple matrices, then add, multiply and transpose them, and qla keeps track of the scale factors and ancilla qubits.

```{eval-rst}
.. plot::

   import numpy as np
   import qla

   # The discrete Laplacian: 2 on the diagonal, -1 next to it
   laplacian = qla.banded_circulant(3, np.array([-1, 2, -1]), is_tridiag=True)
   laplacian.circuit.draw("mpl")
```

## Where to start

- New here? Follow [](getting_started.md): install qla, encode a matrix and read it back.
- Want the ideas behind it? Read [](concepts.md), which also covers the qubit order.
- Know what you need? Go to the guide for it:

| I want to | Guide |
|---|---|
| Encode a banded or tridiagonal matrix, or a unitary | [](guide/block_encodings.md) |
| Add matrices, or combine Pauli operators | [](guide/lcu.md) |
| Multiply matrices | [](guide/products.md) |
| Build a matrix on a larger space, such as a 2D grid | [](guide/tensor_products.md) |
| Take a conjugate transpose | [](guide/adjoints.md) |
| Estimate an expectation value | [](guide/hadamard_test.md) |
| Add integers on a quantum computer | [](guide/arithmetic.md) |

- Prefer complete programs? See the [](examples.md).
- Looking up a function? See the [](api.md).

```{toctree}
:hidden:
:caption: Learn

getting_started
concepts
```

```{toctree}
:hidden:
:caption: Guides

guide/block_encodings
guide/lcu
guide/products
guide/tensor_products
guide/adjoints
guide/hadamard_test
guide/arithmetic
examples
```

```{toctree}
:hidden:
:caption: Reference

api
references
changelog
contributing
```
