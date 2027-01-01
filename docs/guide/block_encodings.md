# Block encodings

## Banded and tridiagonal matrices

{func}`~qla.banded_circulant` encodes a $2^m \times 2^m$ matrix with constant values $\beta$, $a$ and $\gamma$ below, on and above the diagonal:

$$
\begin{pmatrix}
a & \gamma & & \beta \\
\beta & a & \gamma & \\
& \beta & a & \gamma \\
\gamma & & \beta & a
\end{pmatrix}
$$

By default the matrix is periodic, with $\beta$ and $\gamma$ in the corners. Pass `is_tridiag=True` to remove the corners.

The circuit, from [Camps et al. (2024)](../references.md), always uses 3 ancillas. Two of them select a diagonal, `OA` loads its value, and `Oc` moves to the right row:

```{eval-rst}
.. plot::

   import numpy as np
   import qla

   encoding = qla.banded_circulant(2, np.array([0.3, 0.5, 0.2]))
   encoding.circuit.draw("mpl")
```

### Choosing `alpha`

The circuit stores the values as rotation angles, so they must fit in a fixed range. With `alpha` as the scale, they need

$$
|\beta| \le \text{alpha}, \qquad 0 \le a \le 2 \cdot \text{alpha}, \qquad |\gamma| \le \text{alpha}.
$$

The default is 1. The normalisation of the result is 4 times this scale, so use the smallest one that works:

```{doctest}
>>> import numpy as np
>>> import qla
>>> arr = np.array([2.0, 3.0, -1.0])
>>> qla.banded_circulant(3, arr)
Traceback (most recent call last):
    ...
ValueError: arr / alpha must satisfy |beta| <= 1, 0 <= a <= 2 and |gamma| <= 1, got [2.0, 3.0, -1.0]. Increase alpha to scale the entries down.
>>> scale = max(abs(arr[0]), arr[1] / 2, abs(arr[2]))
>>> qla.banded_circulant(3, arr, alpha=float(scale))
BlockEncoding(alpha=8.0, ancillas=3, error=0.0)
```

### Negative diagonals

The main diagonal cannot be negative. Encode $-A$ instead, and flip the sign with a one-term [linear combination](lcu.md), which adds no ancillas:

```{doctest}
>>> positive = qla.banded_circulant(3, np.array([-1, 2, -1]), is_tridiag=True)
>>> qla.lcu([positive], np.array([-1.0]))
BlockEncoding(alpha=4.0, ancillas=3, error=0.0)
```

## Unitary circuits

Any unitary is a block encoding of itself. {func}`~qla.unitary` wraps a circuit so that you can use it with the other functions:

```{doctest}
>>> from qiskit import QuantumCircuit
>>> circuit = QuantumCircuit(2)
>>> _ = circuit.cx(0, 1)
>>> qla.unitary(circuit)
BlockEncoding(alpha=1.0, ancillas=0, error=0.0)
```

The circuit must not contain measurements.

## Your own encodings

If you have a circuit that block-encodes a matrix, create a {class}`~qla.BlockEncoding` directly. Its ancillas must be the first qubits. For example, this circuit applies $\cos(\theta/2)\, I$ when the ancilla is measured as 0:

```{doctest}
>>> theta = 0.8
>>> circuit = QuantumCircuit(2)
>>> _ = circuit.ry(theta, 0)
>>> qla.BlockEncoding(circuit, alpha=1.0, ancillas=1, error=0.0)
BlockEncoding(alpha=1.0, ancillas=1, error=0.0)
```

qla checks that the numbers are in range, but it cannot check that the circuit really encodes your matrix. For small circuits, [read the matrix back](../getting_started.md#read-the-matrix-back) to be sure.

A `BlockEncoding` is immutable. Two encodings are equal when their circuits and all three numbers are equal.
