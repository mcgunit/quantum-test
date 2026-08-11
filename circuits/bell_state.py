from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

circuit = QuantumCircuit(2, 2)

# Put qubit 0 into superposition
circuit.h(0)

# Entangle qubit 1 with qubit 0
circuit.cx(0, 1)

# Measure both qubits
circuit.measure([0, 1], [0, 1])

print(circuit.draw())

simulator = AerSimulator()
result = simulator.run(circuit, shots=1000).result()

counts = result.get_counts()
print(counts)
