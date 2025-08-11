from qiskit import QuantumCircuit
from qla.block_encoding import BlockEncoding
from qiskit_aer import UnitarySimulator
from qiskit import transpile
import numpy as np

# Required conditions
m = 2
alpha = 0.5 # Diagonal entry
beta = -0.5 # sub-diagonal entry
gamma= -0.5 # Super-diagonal entry
be_factor = 1.6 # Block encoding factor
arr = np.array([gamma, alpha, beta])  # Ensure arr is a numpy array

be = BlockEncoding()
res = be.banded_circulant(m, arr, is_tridiag=True, alpha=be_factor)

circ = res.circuit
blck_fac = res.alpha
ancillas = res.num_ancillas
error = res.error

qc = QuantumCircuit(m+ancillas,name="tridiagBE")
# Add swap gates to reverse the order of qubits
for i in range((m+ancillas)//2):
    qc.swap(i, m+ancillas-1-i)

qc.append(circ,list(range(0,m+ancillas)))
for i in range((m+ancillas)//2):
    qc.swap(i, m+ancillas-1-i)

simulator = UnitarySimulator()
np.set_printoptions(
    threshold=np.inf,    # don't truncate
    linewidth=200,       # prevent line-wrapping
    precision=6,         # number of decimal places
    suppress=True        # avoid scientific notation
)

transpiled_qc = transpile(qc, simulator, optimization_level=3)
result = simulator.run(transpiled_qc).result()
unitary = result.get_unitary(transpiled_qc)
unitary_matrix = np.asarray(unitary)[:2**m, :2**m]

print("Block-Encoding Factor:", blck_fac)
print("Number of Ancilla Qubits:", ancillas)
print("Approximation Error:", error)
print("Extracted unitary matrix:")
print(unitary_matrix.real.round(6))
print()