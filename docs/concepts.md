# Concepts

## Block encodings

Quantum circuits are unitary, but most useful matrices are not. A block encoding gets around this by placing the matrix inside a larger unitary:

$$
U = \begin{pmatrix} A/\alpha & * \\ * & * \end{pmatrix}
$$

The extra rows and columns come from ancilla qubits. The top-left block is the part of $U$ where every ancilla starts and ends in $|0\rangle$:

$$
(\langle 0| \otimes I)\, U\, (|0\rangle \otimes I) = A / \alpha .
$$

More precisely, an encoding with error $\epsilon$ satisfies $\lVert A - \alpha\, (\langle 0| \otimes I) U (|0\rangle \otimes I) \rVert \le \epsilon$ in the spectral norm. Every block of a unitary has norm at most 1, so an exact encoding needs $\alpha \ge \lVert A \rVert$.

## Applying the matrix to a state

To apply $A$ to a state $|\psi\rangle$, run the circuit on $|0\rangle|\psi\rangle$ and measure the ancillas. If they are all 0, the remaining qubits hold $A|\psi\rangle$, normalised. This happens with probability

$$
p = \lVert A |\psi\rangle \rVert^2 / \alpha^2 .
$$

So a smaller `alpha` is better: it makes success more likely. This example checks both facts by simulation:

```{doctest}
>>> import numpy as np
>>> from qiskit.quantum_info import Statevector
>>> import qla
>>> encoding = qla.banded_circulant(2, np.array([0.3, 0.5, 0.2]), is_tridiag=True)
>>> psi = np.array([0.5, 0.5, 0.5, 0.5])
>>> ancillas = np.zeros(2**encoding.ancillas)
>>> ancillas[0] = 1
>>> start = Statevector(np.kron(ancillas, psi)).reverse_qargs()
>>> end = start.evolve(encoding.circuit).reverse_qargs()
>>> block = end.data[:4]
>>> print((encoding.alpha * block).real.round(3))
[0.35 0.5  0.5  0.4 ]
>>> print(round(float(np.linalg.norm(block) ** 2), 4))
0.0489
```

The first line printed is $A|\psi\rangle$: each entry is half the sum of a row of $A$. The second is the success probability.

(qubit-order)=
## Qubit order

Every qla circuit puts its qubits in this order:

1. **Ancillas first.** An encoding with `ancillas = k` uses qubits 0 to k − 1 as ancillas.
2. **Matrix qubits last**, for `banded_circulant` with the most significant bit first. Row 1 of a 4 × 4 matrix is the state where the *last* qubit is 1.

Qiskit's {class}`~qiskit.quantum_info.Operator` and {class}`~qiskit.quantum_info.Statevector` use the opposite convention: qubit 0 is the least significant bit. Reversing the qubits converts between the two, and puts the encoded matrix in the top-left corner:

```python
dim = 2 ** (encoding.circuit.num_qubits - encoding.ancillas)
unitary = Operator(encoding.circuit.reverse_bits()).data
matrix = encoding.alpha * unitary[:dim, :dim]
```

`unitary` keeps whatever order your circuit has. If you think of your circuit in Qiskit's order, the matrix you read back this way is that of `circuit.reverse_bits()`.

## How the numbers combine

| Operation | `alpha` | `ancillas` | `error` |
|---|---|---|---|
| `unitary(circuit)` | $1$ | $0$ | $0$ |
| `banded_circulant(m, arr, alpha)` | $4 \cdot$ `alpha` | $3$ | $0$ |
| `lcu(encodings, c)`, $k$ terms | $\alpha \sum_i \lvert c_i \rvert$ | $a + \lceil \log_2 k \rceil$ | $\epsilon \sum_i \lvert c_i \rvert$ |
| `mat_mul(A, B)` | $\alpha_A \alpha_B$ | $a_A + a_B$ | $\alpha_A \epsilon_B + \alpha_B \epsilon_A + \epsilon_A \epsilon_B$ |
| `tensor(A, B)` | $\alpha_A \alpha_B$ | $a_A + a_B$ | $\alpha_A \epsilon_B + \alpha_B \epsilon_A + \epsilon_A \epsilon_B$ |
| `adjoint(A)` | $\alpha_A$ | $a_A$ | $\epsilon_A$ |

Here $\alpha$, $a$ and $\epsilon$ are the values of the inputs, which for `lcu` must all be equal. `alpha` grows with every product, so the success probability shrinks: keep products short.
