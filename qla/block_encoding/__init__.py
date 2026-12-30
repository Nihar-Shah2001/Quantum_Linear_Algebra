"""
Block Encoding module.

This subpackage provides various utilities for constructing block-encoded matrices,
including support for tridiagonal and banded circulant structures.
"""

from .block_encoding import BlockEncoding
from .block_encoding import banded_circulant
from .block_encoding import unitary

__all__ = [
    "BlockEncoding",
    "banded_circulant",
    "unitary",
]