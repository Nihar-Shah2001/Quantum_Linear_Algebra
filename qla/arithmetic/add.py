from qiskit import QuantumCircuit, QuantumRegister
from .utils import adder
from qiskit.circuit import Gate

def adder_circ(n: int) -> Gate:
    """
    Quantum adder circuit |a>|b> -> |a>|a+b> according to implementations
    Vedral, V., Barenco, A., & Ekert, A. (1996). Quantum networks for elementary arithmetic operations. 
    Physical Review A, 54(1), 147.

    Args:
        n (int): Number of qubits in each register (total will be 3n+1 for carry).
    
    Returns:
        QuantumCircuit: The adder circuit.
    """
    if n < 1:
        raise ValueError("Number of qubits must be >= 1")
    
    c = QuantumRegister(n, name="ancillas")
    a = QuantumRegister(n, name="a")
    b = QuantumRegister(n + 1, name="b")

    adder_circ = QuantumCircuit(c, a, b, name=f"ADDER_{n}")
    
    for i in range(n//2):
        adder_circ.swap(a[i], a[n-1-i])

    for i in range((n+1)//2):
        adder_circ.swap(b[i], b[n-i])

    adder_circ.append(adder(n), range(0,3*n+1))

    for i in range((n+1)//2):
        adder_circ.swap(b[i], b[n-i])
    
    return adder_circ