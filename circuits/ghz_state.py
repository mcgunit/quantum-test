from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


circuit = QuantumCircuit(3, 3)

circuit.h(0)
circuit.cx(0, 1)
circuit.cx(1, 2)

circuit.measure([0, 1, 2], [0, 1, 2])

print(circuit.draw())

simulator = AerSimulator()
result = simulator.run(circuit, shots=1000).result()
counts = result.get_counts()

print(counts)