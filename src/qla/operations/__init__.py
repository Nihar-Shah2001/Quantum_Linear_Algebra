"""Operations that build new block encodings from existing ones."""

from .adjoint import adjoint
from .hadamard_test import hadamard_test
from .lcu import lcu
from .mat_mul import mat_mul
from .tensor import tensor

__all__ = ["adjoint", "hadamard_test", "lcu", "mat_mul", "tensor"]
