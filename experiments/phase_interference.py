from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


def run_experiment(apply_z: bool, shots: int = 1000) -> dict[str, int]:
    circuit = QuantumCircuit(1, 1)

    # First Hadamard creates |+>
    circuit.h(0)

    # Z changes |+> into |->
    if apply_z:
        circuit.z(0)

    # Second Hadamard reveals the phase difference
    circuit.h(0)

    circuit.measure(0, 0)

    print("\nCircuit:")
    print(circuit.draw())

    simulator = AerSimulator()
    result = simulator.run(circuit, shots=shots).result()

    return result.get_counts()


without_z = run_experiment(apply_z=False)
with_z = run_experiment(apply_z=True)

print("\nWithout Z gate:")
print(without_z)

print("\nWith Z gate:")
print(with_z)