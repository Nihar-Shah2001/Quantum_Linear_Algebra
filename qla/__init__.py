"""
Quantum Linear Algebra (qla) package.

This package provides quantum linear algebra utilities and algorithms
built as an addon to Qiskit.

Public API:
    - BlockEncoding: Class for creating and working with block encodings
"""

# Expose core classes/functions at package level
from .lcu import lcu
from .block_encoding import banded_circulant

__all__ = [
    "lcu",
    "banded_circulant",
]
