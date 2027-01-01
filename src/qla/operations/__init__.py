"""Operations that build new block encodings from existing ones."""

from .hadamard_test import hadamard_test
from .lcu import lcu
from .mat_mul import mat_mul

__all__ = ["hadamard_test", "lcu", "mat_mul"]
