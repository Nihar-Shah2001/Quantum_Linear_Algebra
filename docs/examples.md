# Example scripts

These complete programs are in the [`examples/` folder](https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/tree/main/examples). Each one uses random inputs, saves a circuit diagram as a PNG file in the current folder, and fails if the quantum result differs from the classical one.

To run them, install the extra packages they need:

```sh
git clone https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra.git
cd Quantum_Linear_Algebra
pip install ".[examples]"
python examples/block_encoding.py
```

## Encode a circulant matrix

Builds the encoding and reads the matrix back. Explained in [](guide/block_encodings.md).

```{literalinclude} ../examples/block_encoding.py
:language: python
```

## Combine unitaries

Adds random unitaries with complex coefficients, then builds a Hadamard test of the result. Explained in [](guide/lcu.md).

```{literalinclude} ../examples/lcu.py
:language: python
```

## Multiply matrices

Multiplies two tridiagonal matrices. Explained in [](guide/products.md).

```{literalinclude} ../examples/mat_mul.py
:language: python
```

## Encode a two-dimensional Laplacian

Adds two tensor products with an identity. Explained in [](guide/tensor_products.md).

```{literalinclude} ../examples/tensor.py
:language: python
```

## Encode a normal matrix

Multiplies the adjoint of a matrix by the matrix itself. Explained in [](guide/adjoints.md).

```{literalinclude} ../examples/adjoint.py
:language: python
```

## Add integers

Simulates the adder with Qiskit Aer. Explained in [](guide/arithmetic.md).

```{literalinclude} ../examples/adder.py
:language: python
```

## Add integers modulo N

Simulates the modular adder with Qiskit Aer. Explained in [](guide/arithmetic.md#adding-modulo-n).

```{literalinclude} ../examples/modular_adder.py
:language: python
```
