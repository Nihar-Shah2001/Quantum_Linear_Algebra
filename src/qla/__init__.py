"""Quantum Linear Algebra (qla): block encodings and related primitives for Qiskit.

Subpackages:
    - qla.block_encoding: the BlockEncoding class and its constructors
    - qla.operations: adjoint, hadamard_test, lcu, mat_mul and tensor, which build on
      existing encodings
    - qla.arithmetic: adder and modular adder circuits

Everything public is also available directly from ``qla``. The package is called
``qlinalg`` on PyPI.
"""

from importlib.metadata import version

from .arithmetic import adder_circ, adder_mod_circ
from .block_encoding import BlockEncoding, banded_circulant, unitary
from .operations import adjoint, hadamard_test, lcu, mat_mul, tensor

__version__ = version("qlinalg")

__all__ = [
    "BlockEncoding",
    "adder_circ",
    "adder_mod_circ",
    "adjoint",
    "banded_circulant",
    "hadamard_test",
    "lcu",
    "mat_mul",
    "tensor",
    "unitary",
]
