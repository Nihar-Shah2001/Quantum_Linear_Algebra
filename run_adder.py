from qiskit_aer import AerSimulator
from qiskit import transpile
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
import numpy as np
from qiskit_aer import AerSimulator
import qla

add1 = np.random.randint(0, 30)
add2 = np.random.randint(0, 30)

n = int(np.ceil(np.log2(max(add1, add2)))) + 1
bin_str1 = format(add1, f'0{n}b')
bin_str2 = format(add2, f'0{n+1}b')

print(bin_str1, bin_str2)
print("The number of bits required is:", n)

qc = QuantumCircuit(3*n+1, n+1, name="Adder")

for idx, bit in enumerate(bin_str1):
    if bit == '1':
        qc.x(idx+n)

for idx, bit in enumerate(bin_str2):
    if bit == '1':
        qc.x(idx+2*n)

qc.append(qla.arithmetic.adder_circ(n), list(range(0, 3*n+1)))

qc.measure(range(2*n,3*n+1),range(n+1))

backend = AerSimulator()
# Transpile the circuit for the backend
tqc = transpile(qc, backend)

# Run the circuit with 1 shot
job = backend.run(tqc, shots=1)
result = job.result()

# Get the counts (measurement results)
counts = result.get_counts()
print(counts)
bitstring = list(counts.keys())[0][::-1]

# # Convert the bitstring to an integer (base 2)
result_int = int(bitstring, 2)
print(add1, add2)
print(f"{result_int}")
if result_int == add1 + add2:
    print("True")
else:
    print("False")

fig = qc.draw('mpl')
fig.savefig('adder_circuit.png')