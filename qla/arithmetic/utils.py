from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
import numpy as np

def sum() -> QuantumCircuit:
    sum = QuantumCircuit(3,name="SUM")
    sum.cx(1,2)
    sum.cx(0,2)
    return sum.to_gate()

def carry() -> QuantumCircuit:
    carry = QuantumCircuit(4,name="CARRY")
    carry.ccx(1,2,3)
    carry.cx(1,2)
    carry.ccx(0,2,3)
    return carry.to_gate()

def adder(n: int) -> QuantumCircuit:
    c = QuantumRegister(n, name="ancillas")
    a = QuantumRegister(n, name="a")
    b = QuantumRegister(n+1, name="b")

    add = QuantumCircuit(c, a, b, name="ADDER")
    for i in range(n):
        if i != n-1:
            add.append(carry(), [c[i], a[i], b[i], c[i+1]])
        else:
            add.append(carry(), [c[i], a[i], b[i], b[i+1]])

    add.cx(a[n-1],b[n-1])

    for i in range(n-1, -1, -1):
        if i!= n-1:
            add.append(carry().inverse(), [c[i], a[i], b[i], c[i+1]])
        add.append(sum(), [c[i], a[i], b[i]])

    return add


def adder_mod(N: int) -> QuantumCircuit:
    """
    Circuit for |a>|b> -> |a>|a+b mod N> where 0<=a,b<N.

    Args:
        n (int): The number of qubits in each register.

    Returns:
        QuantumCircuit: The circuit for computing (a+b) mod N.
    """
    n = int(np.ceil(np.log2(N))) + 1
    N_bin = format(N, f'0{n}b')[::-1]
    
    c = QuantumRegister(n, name="c")
    a = QuantumRegister(n, name="a")
    b = QuantumRegister(n+1, name="b")
    Nreg = QuantumRegister(n, name="N")
    t = QuantumRegister(1, name="t")

    add_mod_N = QuantumCircuit(c, a, b, Nreg, t)

    for i in range(n):
        if N_bin[i] == '1':
            add_mod_N.x(Nreg[i])

    add_mod_N.append(adder(n), c[:] + a[:] + b[:])
    add_mod_N.swap(a,Nreg)
    add_mod_N.append(adder(n).inverse(), c[:] + a[:] + b[:])

    add_mod_N.x(b[n])
    add_mod_N.cx(b[n], t[0])
    add_mod_N.x(b[n])

    for i in range(n):
        if N_bin[i] == '1':
            add_mod_N.cx(t[0],a[i])

    add_mod_N.append(adder(n), c[:] + a[:] + b[:])

    for i in range(n):
        if N_bin[i] == '1':
            add_mod_N.cx(t[0], a[i])

    add_mod_N.swap(a, Nreg)
    add_mod_N.append(adder(n).inverse(), c[:] + a[:] + b[:])
    add_mod_N.cx(b[n], t[0])

    add_mod_N.append(adder(n), c[:] + a[:] + b[:])

    return add_mod_N