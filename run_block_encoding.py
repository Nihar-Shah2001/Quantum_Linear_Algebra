from qiskit import QuantumCircuit
import qla
from qiskit.quantum_info import Operator
import numpy as np

# Required conditions
m = 2 # Number of qubits for the block encoding

# Demonstrating for Unitary
qc = QuantumCircuit(m, name="tridiagBE")
qc.x(0)

unit = qla.block_encoding.unitary(qc)
circ = unit.circuit
anc = unit.ancillas
alpha = unit.alpha
error = unit.error

# Save the circuit to a file
figure = circ.draw('mpl')
figure.savefig('unitary_circuit.png', dpi=300, bbox_inches='tight')
print("Unitary Circuit Block Encoding:")
print("Alpha (Normalization Factor):", alpha)
print("Number of Ancilla Qubits:", anc)
print("Error in Block Encoding:", error)
print()

# Demonstrating for Banded Circulant Block Encoding
# is_tridiag = True # Set to True for tridiagonal structure, False for general banded circulant
# be_factor = 1.6 # Block encoding factor
arr = np.random.rand(3)

# Example for banded circulant block encoding
print("The Original matrix is:")
print(arr)

result = qla.block_encoding.banded_circulant(m, arr, is_tridiag=False, alpha=1)
circuit = result.circuit
ancillas = result.ancillas
alpha = result.alpha
error = result.error

# Save the circuit to a file
fig = circuit.draw('mpl')
fig.savefig('block_encoding_circuit.png', dpi=300, bbox_inches='tight')
qc = QuantumCircuit(m+ancillas,name="tridiagBE")
# Add swap gates to reverse the order of qubits
for i in range((m+ancillas)//2):
    qc.swap(i, m+ancillas-1-i)

qc.append(circuit,list(range(0,m+ancillas)))
for i in range((m+ancillas)//2):
    qc.swap(i, m+ancillas-1-i)

np.set_printoptions(
    threshold=np.inf,    # don't truncate
    linewidth=200,       # prevent line-wrapping
    precision=6,         # number of decimal places
    suppress=True        # avoid scientific notation
)

unitary = Operator(qc).data
unitary_matrix = np.asarray(unitary)[:2**m, :2**m]

print("Alpha (Normalization Factor):", alpha)
print("Number of Ancilla Qubits:", ancillas)
print("Error in Block Encoding:", error)
print("Extracted unitary matrix:")
print(unitary_matrix.real.round(6))
print()