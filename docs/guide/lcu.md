# Linear combinations

{func}`~qla.lcu` encodes a weighted sum $\sum_i c_i A_i$ of block-encoded matrices. The name stands for linear combination of unitaries ([Childs and Wiebe, 2012](../references.md)).

## Example: an Ising Hamiltonian

The transverse-field Ising model on two qubits is a sum of Pauli operators:

$$
H = -Z \otimes Z - 0.5\,(X \otimes I + I \otimes X)
$$

Wrap each term as a unitary, then combine them:

```{doctest}
>>> import numpy as np
>>> from qiskit import QuantumCircuit
>>> from qiskit.quantum_info import Operator
>>> import qla
>>> zz, xi, ix = QuantumCircuit(2), QuantumCircuit(2), QuantumCircuit(2)
>>> _ = zz.z([0, 1]), xi.x(0), ix.x(1)
>>> terms = [qla.unitary(circuit) for circuit in (zz, xi, ix)]
>>> hamiltonian = qla.lcu(terms, np.array([-1.0, -0.5, -0.5]))
>>> hamiltonian
BlockEncoding(alpha=2.0, ancillas=2, error=0.0)
>>> unitary = Operator(hamiltonian.circuit.reverse_bits()).data
>>> print((hamiltonian.alpha * unitary[:4, :4]).real.round(3) + 0.0)
[[-1.  -0.5 -0.5  0. ]
 [-0.5  1.   0.  -0.5]
 [-0.5  0.   1.  -0.5]
 [ 0.  -0.5 -0.5 -1. ]]
```

## How it works

The first ancillas store the index $i$ of a term, so $k$ terms need $\lceil \log_2 k \rceil$ of them. The circuit prepares them in a superposition weighted by $\sqrt{|c_i| \alpha_i}$, where $\alpha_i$ is the `alpha` of term $i$, applies term $i$ when the index is $i$, and undoes the preparation. For two unitaries, one ancilla is enough:

```{eval-rst}
.. plot::

   import numpy as np
   from qiskit import QuantumCircuit
   import qla

   x, z = QuantumCircuit(1), QuantumCircuit(1)
   x.x(0)
   z.z(0)
   combination = qla.lcu([qla.unitary(x), qla.unitary(z)], np.array([0.6, 0.4]))
   combination.circuit.draw("mpl")
```

Coefficients can be negative or complex. The sign or phase is applied together with the term.

## Combining different encodings

The matrices must have the same size, but each encoding can have its own `alpha`, `ancillas` and `error`. For example, subtract a multiple of the identity from a tridiagonal matrix. The first term has `alpha = 4` and 3 ancillas, the second has `alpha = 1` and none:

```{doctest}
>>> laplacian = qla.banded_circulant(2, np.array([-1, 2, -1]), is_tridiag=True)
>>> identity = qla.unitary(QuantumCircuit(2))
>>> shifted = qla.lcu([laplacian, identity], np.array([1.0, -0.5]))
>>> shifted
BlockEncoding(alpha=4.5, ancillas=4, error=0.0)
>>> unitary = Operator(shifted.circuit.reverse_bits()).data
>>> print((shifted.alpha * unitary[:4, :4]).real.round(3) + 0.0)
[[ 1.5 -1.   0.   0. ]
 [-1.   1.5 -1.   0. ]
 [ 0.  -1.   1.5 -1. ]
 [ 0.   0.  -1.   1.5]]
```

The result has `alpha` $= \sum_i |c_i| \alpha_i$, here $1 \cdot 4 + 0.5 \cdot 1$. Terms take turns using the same ancillas, so only the term with the most ancillas counts, plus those that store the index. Since `alpha` adds up term by term, build each encoding with the smallest scale that works for it.

## Cost

Every gate of every term becomes a controlled gate, so the circuit grows with the total number of gates in the terms. Building it takes time but little memory: on a laptop, two terms that act on 15-qubit matrices take about 10 seconds.
