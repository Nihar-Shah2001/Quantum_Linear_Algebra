# Getting started

## Install

qla needs Python 3.10 or newer. Until the first release is on PyPI, install it from GitHub:

```sh
pip install "qla @ git+https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra.git"
```

This also installs Qiskit and NumPy. To draw circuits as figures, add Matplotlib and pylatexenc:

```sh
pip install matplotlib pylatexenc
```

## Encode a matrix

We will encode this 4 × 4 tridiagonal matrix, which acts on 2 qubits:

$$
A = \begin{pmatrix} 0.5 & 0.2 & 0 & 0 \\ 0.3 & 0.5 & 0.2 & 0 \\ 0 & 0.3 & 0.5 & 0.2 \\ 0 & 0 & 0.3 & 0.5 \end{pmatrix}
$$

Pass the number of qubits and the sub-, main- and super-diagonal values, in that order:

```{doctest}
>>> import numpy as np
>>> import qla
>>> encoding = qla.banded_circulant(2, np.array([0.3, 0.5, 0.2]), is_tridiag=True)
>>> encoding
BlockEncoding(alpha=4, ancillas=3, error=0.0)
```

The result is a {class}`~qla.BlockEncoding`. It holds the circuit and three numbers:

- `alpha`: the circuit contains $A / \alpha$, not $A$, because a unitary cannot hold large entries.
- `ancillas`: how many extra qubits the circuit uses.
- `error`: how far the encoded matrix can be from $A$. This construction is exact.

## Read the matrix back

For small circuits you can compute the whole unitary and look at the matrix inside it:

```{doctest}
>>> from qiskit.quantum_info import Operator
>>> unitary = Operator(encoding.circuit.reverse_bits()).data
>>> matrix = encoding.alpha * unitary[:4, :4].real
>>> print(matrix.round(3) + 0.0)
[[0.5 0.2 0.  0. ]
 [0.3 0.5 0.2 0. ]
 [0.  0.3 0.5 0.2]
 [0.  0.  0.3 0.5]]
```

`reverse_bits()` is needed because qla and Qiskit order qubits differently; [](concepts.md#qubit-order) explains it.

## Combine encodings

Encodings can be multiplied and added. The result is another `BlockEncoding`, with its scale worked out for you:

```{doctest}
>>> square = qla.mat_mul(encoding, encoding)
>>> square
BlockEncoding(alpha=16, ancillas=6, error=0.0)
>>> unitary = Operator(square.circuit.reverse_bits()).data
>>> bool(np.allclose(square.alpha * unitary[:4, :4], matrix @ matrix))
True
```

## Next steps

Read [](concepts.md) to see what `alpha` costs you on a quantum computer, or go straight to a guide. The [`examples/` folder](https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/tree/main/examples) has complete scripts to run.
