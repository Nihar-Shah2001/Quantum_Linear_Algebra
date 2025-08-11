"""
block_encoding.py
=================

Implementation for block encoding of matrices.
Supports different matrix structures (tridiagonal, banded circulant).
"""

"""
Block Encoding module.

This subpackage provides various utilities for constructing block-encoded matrices.
"""

from .banded_circulant import banded_circulant

__all__ = ["banded_circulant"]