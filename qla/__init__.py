"""
Quantum Linear Algebra (qla) package.

This package provides quantum linear algebra utilities and algorithms
built as an addon to Qiskit.

Public API:
    - BlockEncoding: Class for creating and working with block encodings
    - lcu: Function for linear combination of unitaries
    - banded_circulant: Function for constructing banded circulant block encodings
"""

# Expose core classes/functions at package level
from .lcu import lcu
from .block_encoding.block_encoding import BlockEncoding, banded_circulant

__all__ = [
    "lcu",
    "BlockEncoding",
    "banded_circulant",
]