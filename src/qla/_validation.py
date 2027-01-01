"""Argument checks shared by the subpackages."""

import operator


def positive_int(value: int, name: str) -> int:
    """Return value as a Python int, requiring it to be an integer of at least 1.

    Args:
        value: The argument to check. NumPy integers are accepted.
        name: The argument's name, used in error messages.

    Returns:
        The value as a built-in int.

    Raises:
        TypeError: If value is not an integer.
        ValueError: If value is less than 1.
    """
    try:
        number = operator.index(value)
    except TypeError:
        msg = f"{name} must be an integer, not {type(value).__name__}."
        raise TypeError(msg) from None
    if number < 1:
        msg = f"{name} must be at least 1, got {number}."
        raise ValueError(msg)
    return number
