from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

circuit = QuantumCircuit(1, 1)

# Create an equal superposition of |0> and |1>
circuit.h(0)

# Convert the quantum state into a classical result
circuit.measure(0, 0)

print(circuit.draw())

simulator = AerSimulator()
job = simulator.run(circuit, shots=1000)
result = job.result()

print(result.get_counts())