# Quantum Linear Algebra (qla)

[![CI](https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/actions/workflows/ci.yml/badge.svg)](https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/actions/workflows/ci.yml)

Quantum Linear Algebra (qla) is a Python library for constructing and manipulating quantum block encodings and related quantum linear algebra primitives. It is designed for educational and research purposes, providing tools to build, analyze, and experiment with block-encoded matrices and the Linear Combination of Unitaries (LCU) method using [Qiskit](https://qiskit.org/).

**[Read the documentation](https://nihar-shah2001.github.io/Quantum_Linear_Algebra/)** for guides and the API reference.

---

## Features

- **Block Encoding Construction**: Easily create block encodings for various matrix structures, including tridiagonal and banded circulant matrices.
- **Linear Combination of Unitaries (LCU)**: Compose new block encodings as linear combinations of existing ones.
- **Matrix products**: Multiply two block-encoded matrices, or take their tensor product.
- **Adjoints**: Encode the conjugate transpose of a block-encoded matrix.
- **Quantum arithmetic**: Ripple-carry adder and modular adder circuits.
- **Qiskit Integration**: All circuits are built using Qiskit and can be visualized, simulated, or run on real quantum hardware.
- **Educational Focus**: Clear API and documentation, suitable for learning and teaching quantum linear algebra concepts.

---

## Background

A **block encoding** of a matrix A is a unitary U whose top-left block is A/α:

```
U = [ A/α  * ]
    [  *   * ]
```

Here α ≥ ‖A‖ is the normalisation factor, and the extra rows and columns come from ancilla qubits. Every function that builds or combines encodings returns a `BlockEncoding` object carrying its `circuit`, `alpha`, `ancillas` and `error`, so encodings can be combined (summed with LCU, multiplied with `mat_mul` or `tensor`) while the normalisation and ancilla count are tracked automatically.

## API

| Function | What it builds | α | Ancillas |
|---|---|---|---|
| `qla.block_encoding.unitary(circuit)` | Wraps a unitary circuit as a trivial block encoding | 1 | 0 |
| `qla.block_encoding.banded_circulant(m, [β, a, γ], is_tridiag, alpha)` | 2ᵐ × 2ᵐ matrix with sub-, main- and super-diagonals β, a, γ. Periodic (circulant) by default, or tridiagonal with `is_tridiag=True`. Follows Camps et al. (2024). | 4·alpha | 3 |
| `qla.lcu(encodings, coefficients)` | Σᵢ cᵢ Aᵢ by PREPARE–SELECT–PREPARE†, for k encodings that share the same α and ancilla count, and any real or complex cᵢ | α·‖c‖₁ | ⌈log₂ k⌉ + those of one input |
| `qla.mat_mul(A, B)` | A·B from block encodings of A and B | α_A·α_B | sum of both |
| `qla.tensor(A, B)` | A ⊗ B from block encodings of A and B, which can differ in size | α_A·α_B | sum of both |
| `qla.adjoint(A)` | A† from a block encoding of A | unchanged | unchanged |
| `qla.hadamard_test(encoding)` | Hadamard-test circuit for estimating ⟨ψ\|U\|ψ⟩ | unchanged | +1 |
| `qla.adder_circ(n)` | \|a⟩\|b⟩ → \|a⟩\|a+b⟩ on n-bit inputs (Vedral, Barenco & Ekert 1996) | – | – |
| `qla.adder_mod_circ(N)` | \|a⟩\|b⟩ → \|a⟩\|(a+b) mod N⟩ for 0 ≤ a, b < N | – | – |

## Quick start

```python
import numpy as np
import qla

m = 3  # operator acts on 3 qubits: an 8 × 8 matrix
A = qla.block_encoding.banded_circulant(m, np.array([0.3, 0.5, 0.2]), is_tridiag=True)
B = qla.block_encoding.banded_circulant(m, np.array([0.1, 0.4, 0.6]), is_tridiag=True)

C = qla.mat_mul(A, B)  # block encoding of A·B
print(C)  # BlockEncoding with alpha=16, ancillas=6, error=0.0
C.circuit.draw("mpl")
```

The scripts in `examples/` are worked examples. Each one builds a circuit, saves a diagram, and checks the result against the classical answer (the adders are simulated with Aer):

| Script | Demonstrates |
|---|---|
| `examples/block_encoding.py` | `banded_circulant`, with the matrix read back from the circuit |
| `examples/lcu.py` | LCU of random unitaries with complex coefficients, plus the Hadamard test |
| `examples/mat_mul.py` | Product of two tridiagonal block encodings, compared with A·B |
| `examples/tensor.py` | 2D Laplacian as a sum of tensor products |
| `examples/adjoint.py` | Normal matrix A†A of a tridiagonal block encoding |
| `examples/adder.py`, `examples/modular_adder.py` | Adder and modular adder on random inputs, simulated with Aer |

## Installation

Requires Python 3.10 or newer. Install it with pip:

```sh
pip install qlinalg
```

The package is called `qlinalg` on PyPI, and you import it as `qla`.

This pulls in Qiskit and NumPy only. Drawing circuits and running the examples also need Matplotlib, pylatexenc and Qiskit Aer, which come with the `examples` extra:

```sh
git clone https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra.git
cd Quantum_Linear_Algebra
pip install ".[examples]"
python examples/mat_mul.py
```

## Conventions

- Ancillas are the first qubits of every circuit. The encoded matrix is the block where all ancillas start and end in |0⟩.
- `banded_circulant` and the adders store the most significant bit first. Qiskit's own matrices use the opposite order, so call `circuit.reverse_bits()` before `Operator(...)` to get the encoded matrix in the top-left corner.
- The work qubits of both adders start and end in |0⟩.
- `hadamard_test` copies `alpha` and `error` from its input so results can be rescaled. Its circuit is not itself a block encoding of the input matrix.

## Project layout

```
src/qla/
├── block_encoding/   BlockEncoding class, unitary, banded_circulant
├── operations/       lcu, mat_mul, tensor, adjoint, hadamard_test
└── arithmetic/       adder_circ, adder_mod_circ
examples/             runnable scripts
tests/                pytest suite
```

Modules whose names start with an underscore are internal.

## Development

See [CONTRIBUTING.md](https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/blob/main/CONTRIBUTING.md) for the setup and the checks every change must pass, and [CHANGELOG.md](https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/blob/main/CHANGELOG.md) for what changed.

## References

- D. Camps, L. Lin, R. Van Beeumen, C. Yang. *Explicit quantum circuits for block encodings of certain sparse matrices.* SIAM J. Matrix Anal. Appl. 45(1), 801–827 (2024).
- V. Vedral, A. Barenco, A. Ekert. *Quantum networks for elementary arithmetic operations.* Phys. Rev. A 54(1), 147 (1996).
- A. M. Childs, N. Wiebe. *Hamiltonian simulation using linear combinations of unitary operations.* Quantum Inf. Comput. 12, 901–924 (2012).

## Citing

If you use qla in your work, please cite it. Use the **Cite this repository** button on GitHub, which reads [CITATION.cff](https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/blob/main/CITATION.cff).

## License

[MIT](https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/blob/main/LICENSE)
