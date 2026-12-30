# Quantum Linear Algebra (qla)

Quantum Linear Algebra (qla) is a Python library for constructing and manipulating quantum block encodings and related quantum linear algebra primitives. It is designed for educational and research purposes, providing tools to build, analyze, and experiment with block-encoded matrices and the Linear Combination of Unitaries (LCU) method using [Qiskit](https://qiskit.org/).

---

## Features

- **Block Encoding Construction**: Easily create block encodings for various matrix structures, including tridiagonal and banded circulant matrices.
- **Linear Combination of Unitaries (LCU)**: Compose new block encodings as linear combinations of existing ones.
- **Matrix products**: Multiply two block-encoded matrices.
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

Here α ≥ ‖A‖ is the normalisation factor, and the extra rows and columns come from ancilla qubits. Every `qla` routine returns a `BlockEncoding` object carrying its `circuit`, `alpha`, `ancillas` and `error`, so encodings can be combined (summed with LCU, multiplied with `mat_mul`) while the normalisation and ancilla count are tracked automatically.

## API

| Function | What it builds | α | Ancillas |
|---|---|---|---|
| `qla.block_encoding.unitary(circuit)` | Wraps a unitary circuit as a trivial block encoding | 1 | 0 |
| `qla.block_encoding.banded_circulant(m, [β, a, γ], is_tridiag, alpha)` | 2ᵐ × 2ᵐ matrix with sub-, main- and super-diagonals β, a, γ. Periodic (circulant) by default, or tridiagonal with `is_tridiag=True`. Follows Camps et al. (2024). | 4·alpha | 3 |
| `qla.lcu(encodings, coefficients)` | Σᵢ cᵢ Uᵢ by PREPARE–SELECT–PREPARE† | ‖c‖₁ | ⌈log₂ k⌉ |
| `qla.mat_mul(A, B)` | A·B from block encodings of A and B | α_A·α_B | sum of both |
| `qla.hadamard_test(encoding)` | Hadamard-test circuit for estimating ⟨ψ\|U\|ψ⟩ | unchanged | +1 |
| `qla.adder_circ(n)` | \|a⟩\|b⟩ → \|a⟩\|a+b⟩ on n-bit inputs (Vedral, Barenco & Ekert 1996) | – | – |
| `qla.adder_mod_circ(N)` | \|a⟩\|b⟩ → \|a⟩\|(a+b) mod N⟩ for 0 ≤ a, b < N | – | – |

## Quick start

```python
import numpy as np
import qla

m = 3                                  # operator acts on 3 qubits: an 8 × 8 matrix
A = qla.block_encoding.banded_circulant(m, np.array([0.3, 0.5, 0.2]), is_tridiag=True)
B = qla.block_encoding.banded_circulant(m, np.array([0.1, 0.4, 0.6]), is_tridiag=True)

C = qla.mat_mul(A, B)                  # block encoding of A·B
print(C)                               # BlockEncoding with alpha=16, ancillas=6, error=0
C.circuit.draw("mpl")
```

The `run_*.py` scripts in the repository root are worked examples. Each one builds a circuit, extracts the encoded block with `qiskit.quantum_info.Operator` (or simulates it with Aer for the adders), and checks it against the classical result:

| Script | Demonstrates |
|---|---|
| `run_block_encoding.py` | `unitary` and `banded_circulant`, and saves circuit diagrams |
| `run_lcu_circuit.py` | LCU of random unitaries, compared with Σ cᵢUᵢ, plus the Hadamard test |
| `run_mat_mul.py` | Product of two tridiagonal block encodings, compared with A·B |
| `run_adder.py`, `run_add_mod.py` | Adder and modular adder on random inputs, simulated with Aer |

## Installation

```sh
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python run_mat_mul.py
```

Tested with Python 3.12, Qiskit 2.6, Qiskit Aer 0.18 and NumPy 2.6.

## Tests

```sh
pytest
```

The tests check that every construction encodes exactly the intended matrix (tridiagonal and circulant encodings, LCU, matrix products), that the adders give the right sums, and that invalid inputs are rejected.

## References

- D. Camps, L. Lin, R. Van Beeumen, C. Yang. *Explicit quantum circuits for block encodings of certain sparse matrices.* SIAM J. Matrix Anal. Appl. 45(1), 801–827 (2024).
- V. Vedral, A. Barenco, A. Ekert. *Quantum networks for elementary arithmetic operations.* Phys. Rev. A 54(1), 147 (1996).
- A. M. Childs, N. Wiebe. *Hamiltonian simulation using linear combinations of unitary operations.* Quantum Inf. Comput. 12, 901–924 (2012).

## License

Educational Use License: free to use, modify and share for educational and research purposes. See [License](License).
