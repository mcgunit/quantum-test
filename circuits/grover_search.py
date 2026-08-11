from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


SHOTS = 1000

circuit = QuantumCircuit(2, 2)


# --------------------------------------------------
# Step 1: Create an equal superposition
# --------------------------------------------------
#
# This puts the circuit into:
#
# (|00> + |01> + |10> + |11>) / 2
#
# Each possible result initially has a probability of 25%.

circuit.h([0, 1])
circuit.barrier(label="Prepare")


# --------------------------------------------------
# Step 2: Oracle marks the target |11>
# --------------------------------------------------
#
# CZ changes the phase of |11>:
#
# |11> amplitude: +1/2 -> -1/2
#
# Measurement probabilities remain unchanged at this point,
# but the phase difference can be used by the diffuser.

circuit.cz(0, 1)
circuit.barrier(label="Oracle")


# --------------------------------------------------
# Step 3: Grover diffuser
# --------------------------------------------------
#
# The diffuser converts the target's phase difference into
# a larger measurement probability.

circuit.h([0, 1])
circuit.x([0, 1])

circuit.cz(0, 1)

circuit.x([0, 1])
circuit.h([0, 1])

circuit.barrier(label="Diffuser")


# --------------------------------------------------
# Step 4: Measure
# --------------------------------------------------

circuit.measure([0, 1], [0, 1])


print(circuit.draw())

simulator = AerSimulator()
result = simulator.run(circuit, shots=SHOTS).result()
counts = result.get_counts()


print("\nRaw measurement counts:")
print(counts)


total = sum(counts.values())

print("\nMeasured probabilities:")

for state, count in sorted(counts.items()):
    probability = count / total
    print(f"  {state}: {count} shots, {probability:.2%}")


best_candidate = max(counts, key=counts.get)

print(f"\nBest candidate: {best_candidate}")