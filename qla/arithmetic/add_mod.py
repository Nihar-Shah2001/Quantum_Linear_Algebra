# Addition Modulo N
from qiskit import QuantumCircuit, QuantumRegister
from .utils import adder_mod
import numpy as np

def adder_mod_circ(N: int) -> QuantumCircuit:
    """
    Circuit for |a>|b> -> |a>|a+b mod N> where 0<=a,b<N.

    Args:
        N (int): The modulus.

    Returns:
        int: The circuit for computing (a+b) mod N.
    """
    if N <= 0:
        raise ValueError("N must be a positive integer >0.")

    n = int(np.ceil(np.log2(N))) + 1

    c = QuantumRegister(n, name="c")
    a = QuantumRegister(n, name="a")
    b = QuantumRegister(n+1, name="b")
    Nreg = QuantumRegister(n, name="N")
    t = QuantumRegister(1, name="t")

    add_mod_N = QuantumCircuit(c, a, b, Nreg, t)

    for i in range(n//2):
        add_mod_N.swap(a[i], a[n-1-i])

    for i in range((n+1)//2):
        add_mod_N.swap(b[i], b[n-i])

    add_mod_N.append(adder_mod(N), c[:] + a[:] + b[:] + Nreg[:] + t[:])

    for i in range((n+1)//2):
        add_mod_N.swap(b[i], b[n-i])

    return add_mod_N