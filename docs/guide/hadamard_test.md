# Hadamard test

{func}`~qla.hadamard_test` estimates an expectation value without reading out the whole state. It adds one qubit that controls the encoding's unitary $U$:

```{eval-rst}
.. plot::

   import numpy as np
   import qla

   encoding = qla.banded_circulant(1, np.array([0.3, 0.5, 0.2]))
   qla.hadamard_test(encoding).circuit.draw("mpl")
```

With the encoding's ancillas in $|0\rangle$ and its matrix qubits in $|\phi\rangle$, the new qubit is measured as 0 with probability

$$
p_0 = \frac{1}{2}\left(1 + \frac{\operatorname{Re} \langle \phi | A | \phi \rangle}{\alpha}\right),
\qquad\text{so}\qquad
\operatorname{Re} \langle \phi | A | \phi \rangle = \alpha\,(2 p_0 - 1).
$$

## Example

Prepare $|\phi\rangle = |{+}{+}\rangle$ on the matrix qubits, which come last, then append the test. The expectation value is the sum of all the entries of $A$ divided by 4:

```{doctest}
>>> import numpy as np
>>> from qiskit import QuantumCircuit
>>> from qiskit.quantum_info import Statevector
>>> import qla
>>> encoding = qla.banded_circulant(2, np.array([0.3, 0.5, 0.2]), is_tridiag=True)
>>> test = qla.hadamard_test(encoding)
>>> circuit = QuantumCircuit(test.circuit.num_qubits)
>>> _ = circuit.h(circuit.qubits[test.ancillas:])
>>> _ = circuit.append(test.circuit, circuit.qubits)
>>> p0 = Statevector(circuit).probabilities([0])[0]
>>> print(round(float(test.alpha * (2 * p0 - 1)), 6))
0.875
```

## Things to know

- On hardware you estimate $p_0$ from repeated measurements. The statistical error of the result is at most $\alpha / \sqrt{\text{shots}}$ (one standard deviation), so a small `alpha` helps here too.
- Only the real part is measured.
- The returned object carries the input's `alpha` and `error` so that you can rescale the result. Its circuit is not itself a block encoding of $A$, so do not pass it to the other operations.
