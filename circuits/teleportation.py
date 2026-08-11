from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer import AerSimulator


# Three quantum bits:
# q0 = state to teleport
# q1 = sender's entangled qubit
# q2 = receiver's entangled qubit
q = QuantumRegister(3, "q")

# Measurement results used for classical corrections
alice_x = ClassicalRegister(1, "alice_x")
alice_z = ClassicalRegister(1, "alice_z")

# Final verification result
result_bit = ClassicalRegister(1, "result")

circuit = QuantumCircuit(q, alice_x, alice_z, result_bit)


# --------------------------------------------------
# Step 1: Prepare the state to teleport on q0
# --------------------------------------------------

# This creates |+> = (|0> + |1>) / sqrt(2)
circuit.h(q[0])
circuit.barrier()


# --------------------------------------------------
# Step 2: Create a Bell pair using q1 and q2
# --------------------------------------------------

circuit.h(q[1])
circuit.cx(q[1], q[2])
circuit.barrier()


# --------------------------------------------------
# Step 3: Bell measurement on q0 and q1
# --------------------------------------------------

circuit.cx(q[0], q[1])
circuit.h(q[0])

circuit.measure(q[1], alice_x[0])
circuit.measure(q[0], alice_z[0])
circuit.barrier()


# --------------------------------------------------
# Step 4: Correct the receiver's qubit
# --------------------------------------------------

# Apply X when the q1 measurement was 1
with circuit.if_test((alice_x, 1)):
    circuit.x(q[2])

# Apply Z when the q0 measurement was 1
with circuit.if_test((alice_z, 1)):
    circuit.z(q[2])

circuit.barrier()


# --------------------------------------------------
# Step 5: Verify that q2 contains |+>
# --------------------------------------------------

# H transforms |+> back into |0>
circuit.h(q[2])
circuit.measure(q[2], result_bit[0])


print(circuit.draw())

simulator = AerSimulator()
job = simulator.run(circuit, shots=1000)
simulation_result = job.result()

counts = simulation_result.get_counts()

print("\nRaw measurement counts:")
print(counts)


# --------------------------------------------------
# Interpret the Qiskit result strings
# --------------------------------------------------

successes = 0
failures = 0

for bit_string, count in counts.items():
    # Because result_bit was added last, its value appears
    # at the left side of Qiskit's result string.
    receiver_result = bit_string.split()[0]

    if receiver_result == "0":
        successes += count
    else:
        failures += count

total = successes + failures

print("\nTeleportation verification:")
print(f"Successful: {successes}/{total} ({successes / total:.2%})")
print(f"Failed:     {failures}/{total} ({failures / total:.2%})")