"""Quantum Linear Algebra (qla): block encodings and related primitives for Qiskit.

Subpackages:
    - qla.block_encoding: the BlockEncoding class and its constructors
    - qla.operations: lcu, mat_mul and hadamard_test, which combine encodings
    - qla.arithmetic: adder and modular adder circuits

Everything public is also available directly from ``qla``. The package is called
``qlinalg`` on PyPI.
"""

from importlib.metadata import version

from .arithmetic import adder_circ, adder_mod_circ
from .block_encoding import BlockEncoding, banded_circulant, unitary
from .operations import hadamard_test, lcu, mat_mul

__version__ = version("qlinalg")

__all__ = [
    "BlockEncoding",
    "adder_circ",
    "adder_mod_circ",
    "banded_circulant",
    "hadamard_test",
    "lcu",
    "mat_mul",
    "unitary",
]
