import qla
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

np.set_printoptions(
    threshold=np.inf,    # don't truncate
    linewidth=200,       # prevent line-wrapping
    precision=6,         # number of decimal places
    suppress=True        # avoid scientific notation
)

m = 3 # Number of qubits
arr1 = np.random.rand(3)
arr2 = np.random.rand(3)
A = qla.block_encoding.banded_circulant(m ,arr1, is_tridiag=True, alpha=1)
B = qla.block_encoding.banded_circulant(m, arr2, is_tridiag=True, alpha=1)
A_mat = np.diag([arr1[1]]*2**m) + np.diag([arr1[0]]*(2**m-1),k=-1) + np.diag([arr1[2]]*(2**m-1),k=1)
B_mat = np.diag([arr2[1]]*(2**m)) + np.diag([arr2[0]]*(2**m-1),k=-1) + np.diag([arr2[2]]*(2**m-1),k=1)
C_mat = A_mat @ B_mat
print(C_mat)
C = qla.mat_mul(A, B)
ancillas = C.ancillas
qc = QuantumCircuit(m +ancillas)

for i in range((m+ancillas)//2):
    qc.swap(i, m+ancillas-1-i)

qc.append(C.circuit, list(range(0,m+ancillas)))
for i in range((m+ancillas)//2):
    qc.swap(i, m+ancillas-1-i)

unitary = Operator(qc).data
unitary_matrix = np.asarray(unitary)[:2**m,:2**m]
print("Alpha (Normalization Factor):", C.alpha)
print("Number of Ancilla Qubits:", C.ancillas)
print("Error in Block Encoding:", C.error)
print("Extracted unitary matrix:")
print(unitary_matrix.real.round(6))

if (np.allclose(unitary_matrix, C_mat/C.alpha)):
    print("True! It is a match!")
else:
    print("False, something went wrong!")
fig = qc.draw('mpl')
fig.savefig('MatMul_circuit.png')
