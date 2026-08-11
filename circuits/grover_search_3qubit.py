from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


TARGET = "101"
SHOTS = 1000
GROVER_ITERATIONS = 2


def apply_oracle(circuit: QuantumCircuit) -> None:
    """
    Mark the target state |101> by changing its phase.

    Qiskit displays measured bit strings as:

        q2 q1 q0

    Therefore, target "101" means:

        q2 = 1
        q1 = 0
        q0 = 1
    """

    # The middle target bit is 0.
    # Temporarily flip q1 so that |101> becomes |111>.
    circuit.x(1)

    # Apply a controlled-controlled-Z gate.
    #
    # Qiskit does not require a separate CCZ instruction:
    #
    # CCZ = H on target + CCX + H on target
    circuit.h(2)
    circuit.ccx(0, 1, 2)
    circuit.h(2)

    # Restore q1.
    circuit.x(1)


def apply_diffuser(circuit: QuantumCircuit) -> None:
    """
    Apply inversion around the average amplitude.
    """

    circuit.h([0, 1, 2])
    circuit.x([0, 1, 2])

    # Apply a controlled-controlled-Z operation.
    circuit.h(2)
    circuit.ccx(0, 1, 2)
    circuit.h(2)

    circuit.x([0, 1, 2])
    circuit.h([0, 1, 2])


def build_grover_circuit(iterations: int) -> QuantumCircuit:
    circuit = QuantumCircuit(3, 3)

    # Create an equal superposition of all eight states.
    circuit.h([0, 1, 2])
    circuit.barrier(label="Prepare")

    for iteration in range(iterations):
        apply_oracle(circuit)
        circuit.barrier(label=f"Oracle {iteration + 1}")

        apply_diffuser(circuit)
        circuit.barrier(label=f"Diffuser {iteration + 1}")

    circuit.measure([0, 1, 2], [0, 1, 2])

    return circuit


circuit = build_grover_circuit(GROVER_ITERATIONS)

print(circuit.draw())

simulator = AerSimulator()
job = simulator.run(circuit, shots=SHOTS)
result = job.result()

counts = result.get_counts()
total = sum(counts.values())

print("\nRaw measurement counts:")
print(counts)

print("\nMeasured probabilities:")

for state, count in sorted(
    counts.items(),
    key=lambda item: item[1],
    reverse=True,
):
    probability = count / total
    marker = " <-- target" if state == TARGET else ""

    print(
        f"  {state}: {count:4d} shots, "
        f"{probability:6.2%}{marker}"
    )

best_candidate = max(counts, key=counts.get)
target_count = counts.get(TARGET, 0)
target_probability = target_count / total

print(f"\nBest candidate: {best_candidate}")
print(
    f"Target probability: "
    f"{target_count}/{total} ({target_probability:.2%})"
)

if best_candidate == TARGET:
    print("Search successful: the target is the most likely result.")
else:
    print("Search unsuccessful: the target was not the most likely result.")