"""Input checks for lcu."""

import numpy as np
import numpy.typing as npt

from qla.block_encoding import BlockEncoding


def check_coefficients(coefficients: npt.NDArray[np.number]) -> None:
    """Require a 1D array of finite numbers that are not all zero.

    Args:
        coefficients: The argument to check.

    Raises:
        TypeError: If coefficients is not a NumPy array.
        ValueError: If its contents or shape are not valid.
    """
    if not isinstance(coefficients, np.ndarray):
        msg = "`coefficients` must be a NumPy array."
        raise TypeError(msg)
    if not np.issubdtype(coefficients.dtype, np.number):
        msg = "`coefficients` must be numeric."
        raise ValueError(msg)
    if coefficients.ndim != 1:
        msg = "`coefficients` must be a 1D array."
        raise ValueError(msg)
    if coefficients.size == 0:
        msg = "`coefficients` must have at least one entry."
        raise ValueError(msg)
    if not np.isfinite(coefficients).all():
        msg = "`coefficients` must be finite."
        raise ValueError(msg)
    if not coefficients.any():
        msg = "`coefficients` cannot all be zero."
        raise ValueError(msg)


def check_encodings(unitaries: list[BlockEncoding], count: int) -> None:
    """Require a list of block encodings that agree in size and properties.

    Args:
        unitaries: The argument to check.
        count: The required length, which must be at least 1.

    Raises:
        TypeError: If unitaries is not a list of BlockEncoding objects.
        ValueError: If the length is wrong or the encodings do not match.
    """
    if not isinstance(unitaries, list):
        msg = "`unitaries` must be a list."
        raise TypeError(msg)
    if len(unitaries) != count:
        msg = "Number of unitaries must match number of coefficients."
        raise ValueError(msg)
    for index, encoding in enumerate(unitaries):
        if not isinstance(encoding, BlockEncoding):
            msg = (
                f"Element at index {index} is not a BlockEncoding "
                f"(found {type(encoding).__name__})."
            )
            raise TypeError(msg)

    properties = {
        "number of qubits": {u.circuit.num_qubits for u in unitaries},
        "number of ancillas": {u.ancillas for u in unitaries},
        "alpha": {u.alpha for u in unitaries},
        "error": {u.error for u in unitaries},
    }
    for name, values in properties.items():
        if len(values) > 1:
            msg = f"All BlockEncodings must have the same {name}."
            raise ValueError(msg)
