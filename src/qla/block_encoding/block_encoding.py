"""The BlockEncoding class."""

import math
from dataclasses import dataclass, field

from qiskit import QuantumCircuit


@dataclass(frozen=True)
class BlockEncoding:
    """A circuit whose unitary contains a scaled matrix A as a block.

    The block is the one selected when all ancillas start and end in ``|0>``. It equals
    A / alpha up to the given error. Ancillas are the first qubits of the circuit.

    Attributes:
        circuit: The circuit implementing the unitary.
        alpha: The normalisation factor.
        ancillas: The number of ancilla qubits.
        error: Upper bound on the spectral norm of A - alpha * block.

    Raises:
        TypeError: If circuit is not a QuantumCircuit.
        ValueError: If a numeric field is out of range.

    Example:
        Measuring the ancilla of this circuit as 0 applies cos(0.4) times the identity:

        >>> from qiskit import QuantumCircuit
        >>> import qla
        >>> circuit = QuantumCircuit(2)
        >>> _ = circuit.ry(0.8, 0)
        >>> encoding = qla.BlockEncoding(circuit, alpha=1.0, ancillas=1, error=0.0)
        >>> encoding.ancillas
        1
    """

    circuit: QuantumCircuit = field(repr=False)
    alpha: float
    ancillas: int
    error: float

    def __post_init__(self) -> None:
        """Reject inconsistent fields.

        Raises:
            TypeError: If circuit is not a QuantumCircuit.
            ValueError: If a numeric field is out of range.
        """
        if not isinstance(self.circuit, QuantumCircuit):
            msg = "circuit must be a QuantumCircuit instance."
            raise TypeError(msg)
        if not (self.alpha > 0 and math.isfinite(self.alpha)):
            msg = f"alpha must be positive and finite, got {self.alpha}."
            raise ValueError(msg)
        if not 0 <= self.ancillas <= self.circuit.num_qubits:
            msg = (
                f"ancillas must be between 0 and {self.circuit.num_qubits}, "
                f"got {self.ancillas}."
            )
            raise ValueError(msg)
        if not self.error >= 0:
            msg = f"error must be non-negative, got {self.error}."
            raise ValueError(msg)

    def __str__(self) -> str:
        """Return a one-line summary."""
        return (
            f"BlockEncoding with alpha={self.alpha}, ancillas={self.ancillas}, "
            f"error={self.error}"
        )
