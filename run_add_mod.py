from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
import numpy as np
import qla
from qiskit_aer import AerSimulator
from qiskit import transpile

N = np.random.randint(1, 15)
add1 = np.random.randint(0, N)
add2 = np.random.randint(0, N)

print("a = ", add1)
print("b = ", add2)
print("N = ", N)

n = int(np.ceil(np.log2(N))) + 1

a_bin = format(add1, f'0{n}b')
b_bin = format(add2, f'0{n+1}b')
print(a_bin, b_bin)

c = QuantumRegister(n, name="c")
a = QuantumRegister(n, name="a")
b = QuantumRegister(n+1, name="b")
Nreg = QuantumRegister(n, name="N")
t = QuantumRegister(1, name="t")
measure = ClassicalRegister(n+1, name="measure")

add_mod_N = QuantumCircuit(c, a, b, Nreg, t, measure, name=f"ADDER_MOD_{N}")

for i in range(n):
    if a_bin[i] == '1':
        add_mod_N.x(a[i])

for i in range(n+1):
    if b_bin[i] == '1':
        add_mod_N.x(b[i])

add_mod_N.append(qla.arithmetic.adder_mod_circ(N), c[:] + a[:] + b[:] + Nreg[:] + t[:])
    
add_mod_N.measure(b, measure)

fig = add_mod_N.draw('mpl')
fig.savefig('adder_mod.png')

backend = AerSimulator()
# Transpile the circuit for the backend
tqc = transpile(add_mod_N, backend)

# Run the circuit with 1 shot
job = backend.run(tqc, shots=1)
result = job.result()

# Get the counts (measurement results)
counts = result.get_counts()
print(counts)
bitstring = list(counts.keys())[0][::-1]

# # Convert the bitstring to an integer (base 2)
result_int = int(bitstring, 2)
print("a = ", add1)
print("b = ", add2)
print("N = ", N)
print("result (classical) = ", (add1 + add2) % N)
print("result (quantum) = ", result_int)
if result_int == (add1 + add2) % N:
    print("True")
else:
    print("False")


