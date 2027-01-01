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

The ancillas store the index $i$ of a term, so $k$ terms need $\lceil \log_2 k \rceil$ of them. The circuit prepares them in a superposition weighted by $\sqrt{|c_i|}$, applies term $i$ when the index is $i$, and undoes the preparation. With two terms, one ancilla is enough:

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

## Combining scaled encodings

All the inputs must have the same number of qubits and ancillas, and the same `alpha` and `error`. If two matrices need different scales, build both with the larger one:

```{doctest}
>>> small, large = np.array([0.3, 0.5, 0.2]), np.array([1.5, 2.0, 1.0])
>>> encodings = [qla.banded_circulant(2, arr, alpha=1.5) for arr in (small, large)]
>>> qla.lcu(encodings, np.array([1.0, 2.0]))
BlockEncoding(alpha=18.0, ancillas=4, error=0.0)
```

## Cost

Every gate of every term becomes a controlled gate, so the circuit grows with the total number of gates in the terms. Building it takes time but little memory: on a laptop, two terms that act on 15-qubit matrices take about 10 seconds.
