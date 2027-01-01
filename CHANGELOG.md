# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.2.0] - 2027-01-01

New operations on block encodings, and a more flexible `lcu`.

### Fixed

- `mat_mul` reported an `error` that was too small when both inputs had one, because it left out the product of the two errors.

### Changed

- `lcu` accepts terms with different `alpha`, `ancillas` and `error`. Only the sizes of the matrices must match.

### Added

- `adjoint` encodes the conjugate transpose of a block-encoded matrix.
- `tensor` encodes the tensor product of two block-encoded matrices.

## [0.1.0] - 2027-01-01

First version that can be installed as a package. It is called `qlinalg` on PyPI and is imported as `qla`.

### Fixed

- `lcu` encoded the wrong matrix for negative or complex coefficients.
- `lcu` ignored the `alpha` of its inputs when computing its own `alpha`, and overstated `error` by the same factor.
- `lcu` crashed when given a single term.
- `lcu` could be off by about 1e-5 while reporting no error, because it turned every term into a dense matrix. It now controls the gates of each term, which is exact, faster, and works for larger matrices. Some valid inputs also crashed inside Qiskit.
- `adder_circ` and `adder_mod_circ` returned the `a` register with its bits reversed.
- `adder_mod_circ` left N in a work register, so applying the circuit twice gave wrong results.
- `banded_circulant` checked its input before dividing by `alpha`, so some invalid inputs, including NaN, produced a circuit of NaNs, and some valid ones were rejected.
- `hadamard_test` crashed on encodings built by `banded_circulant` or `mat_mul`.

### Changed

- Qiskit 2.1 or newer is required, because 2.0 implements one controlled gate (ECR) wrongly.
- The license is now MIT. It was a custom license that did not allow commercial use.
- The code moved to `src/qla`. `lcu`, `mat_mul` and `hadamard_test` are in `qla.operations`; `from qla.lcu import lcu` becomes `from qla import lcu`.
- `BlockEncoding` is immutable and is created with all its fields: `BlockEncoding(circuit, alpha, ancillas, error)`. Use the functions `qla.unitary` and `qla.banded_circulant` instead of the methods of the same names.
- `is_tridiag` must be passed to `banded_circulant` by keyword.
- Sizes that are not integers raise `TypeError` instead of `ValueError`. NumPy integers are accepted.

### Added

- A [documentation site](https://nihar-shah2001.github.io/Quantum_Linear_Algebra/) with guides, examples and an API reference.
- Type annotations for the whole package, with a `py.typed` marker.
- Validation of the arguments of `lcu`, `mat_mul`, `hadamard_test` and `BlockEncoding`.

[Unreleased]: https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/releases/tag/v0.1.0
