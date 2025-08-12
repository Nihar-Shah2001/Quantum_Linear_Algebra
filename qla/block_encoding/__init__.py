"""
Block Encoding module.

This subpackage provides various utilities for constructing block-encoded matrices,
including support for tridiagonal and banded circulant structures.
"""

from .block_encoding import banded_circulant

__all__ = ["banded_circulant"]