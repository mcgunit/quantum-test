from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector


def inspect_state(name: str, circuit: QuantumCircuit) -> None:
    state = Statevector.from_instruction(circuit)

    print(f"\n{name}")
    print("-" * len(name))

    print("Circuit:")
    print(circuit.draw())

    print("Statevector:")
    print(state)

    print("Amplitudes:")
    for basis_state, amplitude in state.to_dict().items():
        print(f"  |{basis_state}>: {amplitude}")

    print("Measurement probabilities:")
    for basis_state, probability in state.probabilities_dict().items():
        print(f"  P({basis_state}) = {probability:.2%}")


# Create the |+> state:
#
# |+> = (|0> + |1>) / sqrt(2)
plus_circuit = QuantumCircuit(1)
plus_circuit.h(0)


# Create the |-> state:
#
# |-> = (|0> - |1>) / sqrt(2)
minus_circuit = QuantumCircuit(1)
minus_circuit.h(0)
minus_circuit.z(0)


inspect_state("|+> state", plus_circuit)
inspect_state("|-> state", minus_circuit)