import numpy as np
import pytest
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, transpile

import qla

aer = pytest.importorskip("qiskit_aer")


def _run_once(qc: QuantumCircuit) -> int:
    backend = aer.AerSimulator()
    counts = backend.run(transpile(qc, backend), shots=1).result().get_counts()
    return int(next(iter(counts))[::-1], 2)


@pytest.mark.parametrize("a, b", [(0, 0), (3, 5), (7, 7), (13, 2)])
def test_adder_computes_sum(a, b):
    n = max(1, int(np.ceil(np.log2(max(a, b, 1) + 1))))
    qc = QuantumCircuit(3 * n + 1, n + 1)
    for idx, bit in enumerate(format(a, f"0{n}b")):
        if bit == "1":
            qc.x(idx + n)
    for idx, bit in enumerate(format(b, f"0{n + 1}b")):
        if bit == "1":
            qc.x(idx + 2 * n)
    qc.append(qla.arithmetic.adder_circ(n), range(3 * n + 1))
    qc.measure(range(2 * n, 3 * n + 1), range(n + 1))
    assert _run_once(qc) == a + b


@pytest.mark.parametrize("a, b, N", [(0, 0, 5), (3, 4, 5), (6, 6, 7), (2, 9, 11)])
def test_adder_mod_computes_sum_mod_n(a, b, N):
    n = int(np.ceil(np.log2(N))) + 1
    c, ra, rb = QuantumRegister(n), QuantumRegister(n), QuantumRegister(n + 1)
    nreg, t, out = QuantumRegister(n), QuantumRegister(1), ClassicalRegister(n + 1)
    qc = QuantumCircuit(c, ra, rb, nreg, t, out)
    for i, bit in enumerate(format(a, f"0{n}b")):
        if bit == "1":
            qc.x(ra[i])
    for i, bit in enumerate(format(b, f"0{n + 1}b")):
        if bit == "1":
            qc.x(rb[i])
    qc.append(qla.arithmetic.adder_mod_circ(N), c[:] + ra[:] + rb[:] + nreg[:] + t[:])
    qc.measure(rb, out)
    assert _run_once(qc) == (a + b) % N
