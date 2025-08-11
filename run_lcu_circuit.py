import numpy as np
from qiskit.circuit.random import random_circuit
import qla
import matplotlib.pyplot as plt
from qiskit.quantum_info import Operator
from qiskit import QuantumCircuit

np.set_printoptions(
    threshold=np.inf,    # don't truncate
    linewidth=200,       # prevent line-wrapping
    precision=6,         # number of decimal places
    suppress=True        # avoid scientific notation
)

n = 3 # Number of terms
m = 2 # Operator qubits
num_ancillas = int(np.ceil(np.log2(n)))

unitaries = []
for i in range(n):
    unitaries.append(random_circuit(m, 2, seed=None))

coeffs = np.random.rand(n)# + 1j * np.random.rand(n)

qc = QuantumCircuit(num_ancillas + m, name="LCU")

for i in range((m ) // 2):
    qc.swap(i+num_ancillas, m + num_ancillas - 1 - i)

lcu = qla.lcu(unitaries, coeffs)

qc.append(lcu, list(range(num_ancillas + m)))

for i in range((m ) // 2):
    qc.swap(i + num_ancillas, m + num_ancillas - 1 - i)

unitary_matrix = Operator(qc.reverse_bits()).data
B = np.linalg.norm(coeffs, ord=1) * unitary_matrix[:2**m,:2**m]
print("Unitary Matrix = \n", B)

A = np.zeros((2**m, 2**m), dtype=complex)
for i, coeff in enumerate(coeffs):
    if (coeff!=0):
        A += coeff * Operator(unitaries[i]).data

print("CORRECT ANSWER:")
print(A)

print(" The answer is: ", np.allclose(A, B))

qc.draw('mpl')
plt.show()

