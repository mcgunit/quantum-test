# Quantum Computing Learning Lab

A practical Python and Qiskit learning repository for exploring quantum computing concepts with local simulation.

This repository progresses from individual qubits and measurement to entanglement, teleportation, quantum interference, Grover search, artificial noise, and hardware-style circuit transpilation. It also outlines a practical machine-selection experiment based on capacity and energy constraints.

> **Scope:** The examples use local simulation with Qiskit Aer. They are educational experiments and do not demonstrate quantum performance advantage over classical computing.

## Goals

- Understand how quantum circuits differ from conventional programs.
- Learn how qubits, gates, amplitudes, phases, and measurements work.
- Integrate quantum routines into ordinary Python applications.
- Explore search problems with Grover's algorithm.
- Compare ideal and noisy simulations.
- Understand how logical circuits are translated into hardware-style gates.
- Prepare for small hybrid quantum-classical application experiments.

## Environment

The experiments were developed with:

```text
Python virtual environment
Qiskit 2.5.1
Qiskit Aer
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required packages:

```bash
pip install qiskit qiskit-aer matplotlib
```

Save the installed package versions:

```bash
pip freeze > requirements.txt
```

Verify the installation:

```bash
python -c "import qiskit; import qiskit_aer; print(qiskit.__version__)"
```

## Suggested repository structure

```text
quantum-lab/
├── circuits/
│   ├── __init__.py
│   ├── random_bit.py
│   ├── bell_state.py
│   ├── ghz_state.py
│   ├── teleportation.py
│   ├── phase_interference.py
│   ├── grover_search.py
│   ├── grover_search_3qubit.py
│   └── grover_configurable.py
├── experiments/
│   ├── __init__.py
│   ├── inspect_phase.py
│   ├── noisy_grover.py
│   ├── transpile.py
│   └── test_all_grover_targets.py
├── practical/
│   └── machine_selection.py
├── README.md
└── requirements.txt
```

The empty `__init__.py` files allow experiments to import code from other project directories and to run as Python modules.

---

# Experiment 1: Quantum random bit

**File:** `circuits/random_bit.py`

This circuit places a single qubit into an equal superposition using a Hadamard gate and then measures it repeatedly.

```python
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


circuit = QuantumCircuit(1, 1)
circuit.h(0)
circuit.measure(0, 0)

print(circuit.draw())

simulator = AerSimulator()
result = simulator.run(circuit, shots=1000).result()

print(result.get_counts())
```

Run:

```bash
python circuits/random_bit.py
```

Example result:

```text
{'0': 499, '1': 501}
```

## Lesson

A single execution produces one classical result. Repeating the circuit with many **shots** estimates the measurement probability distribution. The theoretical distribution is 50% `0` and 50% `1`, but finite samples normally fluctuate around those values.

---

# Experiment 2: Bell-state entanglement

**File:** `circuits/bell_state.py`

```python
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


circuit = QuantumCircuit(2, 2)

circuit.h(0)
circuit.cx(0, 1)
circuit.measure([0, 1], [0, 1])

print(circuit.draw())

simulator = AerSimulator()
result = simulator.run(circuit, shots=1000).result()

print(result.get_counts())
```

Run:

```bash
python circuits/bell_state.py
```

Example result:

```text
{'00': 504, '11': 496}
```

The ideal Bell state is:

```text
(|00> + |11>) / sqrt(2)
```

Its theoretical measurement probabilities are:

```text
P(00) = 50%
P(11) = 50%
P(01) = 0%
P(10) = 0%
```

## Lesson

`00` is not more correct than `11` when it occurs slightly more frequently. The dictionary contains sampled counts, not confidence scores. The two valid outcomes are random but correlated.

If the CNOT gate is removed, qubit 0 remains random while qubit 1 remains `0`. Because Qiskit displays bit strings in the order `q1 q0`, the expected results become approximately `00` and `01`.

---

# Experiment 3: Three-qubit GHZ state

**File:** `circuits/ghz_state.py`

```python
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

print(result.get_counts())
```

Run:

```bash
python circuits/ghz_state.py
```

Example result:

```text
{'111': 476, '000': 524}
```

The circuit creates:

```text
(|000> + |111>) / sqrt(2)
```

## Lesson

The GHZ state extends the Bell-state idea from two correlated qubits to three.

---

# Experiment 4: Quantum teleportation

**File:** `circuits/teleportation.py`

Quantum teleportation transfers the state of one qubit to another using:

- A shared Bell pair
- Two measurements
- Two classical measurement bits
- Conditional X and Z corrections

The experiment uses:

```text
q0 = state to teleport
q1 = sender's Bell-pair qubit
q2 = receiver's Bell-pair qubit
```

The input state is `|+>`:

```text
(|0> + |1>) / sqrt(2)
```

For verification, a final Hadamard gate converts the teleported `|+>` state into `|0>`. An ideal simulation should therefore report 100% successful verification.

```python
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer import AerSimulator


q = QuantumRegister(3, "q")
alice_x = ClassicalRegister(1, "alice_x")
alice_z = ClassicalRegister(1, "alice_z")
result_bit = ClassicalRegister(1, "result")

circuit = QuantumCircuit(q, alice_x, alice_z, result_bit)

# Prepare |+> on q0.
circuit.h(q[0])
circuit.barrier()

# Create a Bell pair using q1 and q2.
circuit.h(q[1])
circuit.cx(q[1], q[2])
circuit.barrier()

# Bell measurement on q0 and q1.
circuit.cx(q[0], q[1])
circuit.h(q[0])
circuit.measure(q[1], alice_x[0])
circuit.measure(q[0], alice_z[0])
circuit.barrier()

# Apply receiver corrections from the classical results.
with circuit.if_test((alice_x, 1)):
    circuit.x(q[2])

with circuit.if_test((alice_z, 1)):
    circuit.z(q[2])

circuit.barrier()

# Verify that q2 contains |+>.
circuit.h(q[2])
circuit.measure(q[2], result_bit[0])

print(circuit.draw())

simulator = AerSimulator()
counts = simulator.run(circuit, shots=1000).result().get_counts()

print("Raw measurement counts:")
print(counts)

successes = 0
failures = 0

for bit_string, count in counts.items():
    receiver_result = bit_string.split()[0]

    if receiver_result == "0":
        successes += count
    else:
        failures += count

total = successes + failures

print(f"Successful: {successes}/{total} ({successes / total:.2%})")
print(f"Failed:     {failures}/{total} ({failures / total:.2%})")
```

Run:

```bash
python circuits/teleportation.py
```

Example result:

```text
{'0 0 0': 225, '0 1 0': 248, '0 0 1': 254, '0 1 1': 273}
Successful: 1000/1000 (100.00%)
Failed:     0/1000 (0.00%)
```

The output register order is:

```text
result alice_z alice_x
```

All four sender measurement combinations are valid. The final verification bit should always be `0` in the ideal simulation.

## Lesson

Quantum teleportation transfers a state, not matter. The original state is destroyed by measurement, and classical communication is required to apply the receiver correction.

---

# Experiment 5: Phase and interference

**File:** `circuits/phase_interference.py`

```python
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


def run_experiment(apply_z: bool, shots: int = 1000) -> dict[str, int]:
    circuit = QuantumCircuit(1, 1)

    circuit.h(0)

    if apply_z:
        circuit.z(0)

    circuit.h(0)
    circuit.measure(0, 0)

    print("\nCircuit:")
    print(circuit.draw())

    simulator = AerSimulator()
    return simulator.run(circuit, shots=shots).result().get_counts()


without_z = run_experiment(apply_z=False)
with_z = run_experiment(apply_z=True)

print("\nWithout Z gate:")
print(without_z)

print("\nWith Z gate:")
print(with_z)
```

Expected:

```text
Without Z gate:
{'0': 1000}

With Z gate:
{'1': 1000}
```

The circuits demonstrate:

```text
H|+> = |0>
H|-> = |1>
```

## Lesson

A phase difference may be invisible when measured immediately, but a later gate can convert the phase difference into different measurement probabilities. Quantum algorithms use interference to increase useful amplitudes and suppress unwanted amplitudes.

---

# Experiment 6: Inspecting statevectors

**File:** `experiments/inspect_phase.py`

```python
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


plus_circuit = QuantumCircuit(1)
plus_circuit.h(0)

minus_circuit = QuantumCircuit(1)
minus_circuit.h(0)
minus_circuit.z(0)

inspect_state("|+> state", plus_circuit)
inspect_state("|-> state", minus_circuit)
```

Run:

```bash
python experiments/inspect_phase.py
```

Important statevector values:

```text
|+> = [ 0.7071,  0.7071]
|-> = [ 0.7071, -0.7071]
```

Both states have the same immediate measurement probabilities:

```text
P(0) = 50%
P(1) = 50%
```

## Lesson

Measurement probabilities are obtained from squared amplitude magnitudes. A negative amplitude can therefore produce the same immediate probability while still affecting subsequent interference.

---

# Experiment 7: Two-qubit Grover search

**File:** `circuits/grover_search.py`

This experiment searches four possible states and phase-marks `11`.

```text
Candidates: 00, 01, 10, 11
Target:     11
```

The main circuit stages are:

```text
Uniform superposition
        ↓
Oracle phase-marks 11
        ↓
Grover diffuser
        ↓
Measurement
```

In the ideal two-qubit case, one Grover iteration amplifies `11` from 25% to 100%.

Example result:

```text
{'11': 1000}
Best candidate: 11
```

## Lesson

The oracle alone changes the target's phase but not its immediate measurement probability. The diffuser converts the phase marking into measurable amplitude amplification.

---

# Experiment 8: Three-qubit Grover search

**File:** `circuits/grover_search_3qubit.py`

This experiment expands the search space to eight states:

```text
000, 001, 010, 011, 100, 101, 110, 111
```

The target `101` starts with probability:

```text
1 / 8 = 12.5%
```

Typical target probabilities are:

```text
0 iterations: about 12.5%
1 iteration:  about 78.1%
2 iterations: about 94.5%
3 iterations: about 33.0%
```

Example result with two iterations:

```text
101: 955 shots, 95.50%
Best candidate: 101
```

## Lesson

More Grover iterations are not always better. Amplitude amplification behaves like a rotation toward and then away from the target state. Three iterations overshoot the optimum for this search space.

---

# Experiment 9: Configurable Grover target

**File:** `circuits/grover_configurable.py`

The configurable version separates the target definition from the Grover algorithm.

Example commands:

```bash
python circuits/grover_configurable.py 101
python circuits/grover_configurable.py 010 --shots 5000
python circuits/grover_configurable.py 000 --iterations 1
```

Examples observed during testing:

```text
Target 101, 2 iterations, 1000 shots:
Target probability: 93.80%

Target 010, 2 iterations, 5000 shots:
Target probability: 94.54%

Target 000, 1 iteration, 1000 shots:
Target probability: 78.30%
```

The configurable oracle temporarily maps the selected target to `111`, phase-marks it, and undoes the mapping.

For example:

```text
010
 ↓ X on zero-valued positions
111
 ↓ controlled phase flip
-111
 ↓ undo the X gates
-010
```

The reusable Python interface is:

```python
counts = run_grover_search(
    target="010",
    shots=1000,
)

best_candidate = max(counts, key=counts.get)
```

## Lesson

This provides a conventional application boundary around a quantum routine. However, the answer is still encoded directly in the oracle, making this a learning tool rather than a real problem solver.

---

# Experiment 10: Ideal versus noisy Grover search

**File:** `experiments/noisy_grover.py`

This experiment adds artificial errors:

```text
Single-qubit H and X error: 0.5%
Two-qubit CX error:        2.0%
Three-qubit CCX error:     4.0%
Readout 0 reported as 1:   2.0%
Readout 1 reported as 0:   3.0%
```

These values are educational assumptions and do not describe a specific processor.

Run:

```bash
python -m experiments.noisy_grover
```

One observed comparison was:

```text
Ideal target probability: 94.40%
Noisy target probability: 68.40%
Absolute loss:             26.00 percentage points
Relative loss:             27.54%
```

The target remained the most frequently measured state, despite substantial probability loss.

## Iteration comparison

An observed comparison was:

```text
Iterations  Depth  Ideal    Noisy
0           2      12.54%   12.48%
1           12     77.94%   63.18%
2           22     94.68%   68.50%
3           32     32.60%   24.28%
```

## Noise crossover

The CCX error experiment compared one and two Grover iterations while keeping other artificial error rates unchanged.

Observed crossover:

```text
8% CCX error:
    1 iteration = 59.60%
    2 iterations = 60.58%

10% CCX error:
    1 iteration = 57.96%
    2 iterations = 55.41%
```

The crossover lies approximately between 8% and 10% for this particular simulated model and sampling configuration.

## Lesson

The mathematically optimal circuit is not necessarily the best circuit under noise. A deeper circuit can have higher ideal success probability but accumulate enough errors that a shallower circuit performs better.

---

# Experiment 11: Transpilation

**File:** `experiments/transpile.py`

A logical circuit may use gates that are not directly available on physical hardware. Transpilation rewrites the circuit into a supported gate set and may also optimize it.

## Initial simulator-target transpilation

An initial transpilation produced:

```text
Logical circuit:
Depth: 22
Gate counts: {'h': 23, 'x': 16, 'barrier': 5, 'ccx': 4, 'measure': 3}

Transpiled circuit:
Depth: 14
Gate counts: {'u2': 8, 'h': 7, 'barrier': 5, 'x': 4,
              'ccx': 4, 'u1': 4, 'measure': 3}
```

The `ccx` gates remained because the selected simulator target accepted them.

## Restricted hardware-style basis

Forcing this basis:

```python
basis_gates=["rz", "sx", "x", "cx"]
```

produced:

```text
Logical circuit
Depth: 22
Size: 46
Gate counts: {'h': 23, 'x': 16, 'barrier': 5, 'ccx': 4, 'measure': 3}

Hardware-style transpiled circuit
Depth: 68
Size: 108
Gate counts: {'rz': 56, 'cx': 24, 'sx': 19, 'x': 6,
              'barrier': 5, 'measure': 3}
```

The four logical CCX gates were fully decomposed. In this compilation, they contributed to a circuit containing 24 CX gates.

The resulting circuit also displayed a global phase of `5π/4`. A global phase applies equally to all amplitudes and does not alter measurement probabilities.

## Lesson

The cost of a quantum algorithm depends on more than its logical circuit:

- Native gate set
- Physical qubit connectivity
- Routing overhead
- Gate errors
- Readout errors
- Circuit depth
- Transpiler optimization

The restricted-basis experiment is hardware-style but not yet specific to a real processor because it does not use a device coupling map or device calibration data.

---

# From a known target to a real problem

The configurable Grover experiment answers:

```text
Find the state that equals a target already supplied to the oracle.
```

A real application instead defines a condition:

```python
def is_solution(candidate, x, y):
    return some_condition(candidate, x, y)
```

The quantum circuit should phase-mark candidates satisfying that condition without receiving the solution directly.

A hybrid workflow becomes:

```text
Classical inputs x and y
        ↓
Build a problem-specific oracle
        ↓
Candidate z values represented by qubits
        ↓
Quantum search or optimization
        ↓
Measurement counts
        ↓
Classical ranking and validation
        ↓
Return a valid or best candidate z
```

Known classical inputs do not always require their own qubit registers. They can configure the circuit while only candidate solutions are represented by qubits. Inputs require quantum registers when the selected algorithm needs them in superposition or entangled with other data.

---

# Practical example: machine capacity and energy selection

This example moves from a known target to a small constraint problem.

## Problem definition

Assume three machines:

| Bit | Machine | Capacity | Energy |
|---|---|---:|---:|
| `q0` | Machine A | 4 | 5 |
| `q1` | Machine B | 6 | 8 |
| `q2` | Machine C | 3 | 2 |

The three-bit candidate represents a machine selection. Qiskit measurement strings are displayed as `q2 q1 q0`.

| Candidate | Selected machines | Capacity | Energy |
|---|---|---:|---:|
| `000` | None | 0 | 0 |
| `001` | A | 4 | 5 |
| `010` | B | 6 | 8 |
| `011` | A and B | 10 | 13 |
| `100` | C | 3 | 2 |
| `101` | A and C | 7 | 7 |
| `110` | B and C | 9 | 10 |
| `111` | A, B, and C | 13 | 15 |

Given:

```text
Required capacity: 7
Maximum energy:    10
```

The valid selections are:

```text
101 = A + C, capacity 7, energy 7
110 = B + C, capacity 9, energy 10
```

## Classical reference implementation

Before creating a quantum oracle, enumerate and validate every candidate classically. This provides the expected answer set for testing.

**File:** `practical/machine_selection.py`

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Machine:
    name: str
    capacity: int
    energy: int


MACHINES = [
    Machine("A", capacity=4, energy=5),  # q0
    Machine("B", capacity=6, energy=8),  # q1
    Machine("C", capacity=3, energy=2),  # q2
]


def decode_selection(bit_string: str) -> list[Machine]:
    """Decode a Qiskit-style q2 q1 q0 measurement string."""

    if len(bit_string) != len(MACHINES):
        raise ValueError(
            f"Selection must contain exactly {len(MACHINES)} bits."
        )

    if any(bit not in "01" for bit in bit_string):
        raise ValueError("Selection may contain only 0 and 1.")

    qubit_values = [int(bit) for bit in reversed(bit_string)]

    return [
        machine
        for machine, selected in zip(MACHINES, qubit_values)
        if selected
    ]


def evaluate_selection(bit_string: str) -> dict:
    selected = decode_selection(bit_string)

    return {
        "bit_string": bit_string,
        "machines": [machine.name for machine in selected],
        "capacity": sum(machine.capacity for machine in selected),
        "energy": sum(machine.energy for machine in selected),
    }


def is_valid_selection(
    bit_string: str,
    required_capacity: int,
    maximum_energy: int,
) -> bool:
    result = evaluate_selection(bit_string)

    return (
        result["capacity"] >= required_capacity
        and result["energy"] <= maximum_energy
    )


def find_valid_selections(
    required_capacity: int,
    maximum_energy: int,
) -> list[dict]:
    valid = []

    for candidate_number in range(2 ** len(MACHINES)):
        bit_string = format(candidate_number, f"0{len(MACHINES)}b")

        if is_valid_selection(
            bit_string,
            required_capacity,
            maximum_energy,
        ):
            valid.append(evaluate_selection(bit_string))

    return valid


def choose_lowest_energy(valid_selections: list[dict]) -> dict | None:
    if not valid_selections:
        return None

    return min(
        valid_selections,
        key=lambda result: (
            result["energy"],
            -result["capacity"],
            result["bit_string"],
        ),
    )


def main() -> None:
    required_capacity = 7
    maximum_energy = 10

    valid = find_valid_selections(
        required_capacity=required_capacity,
        maximum_energy=maximum_energy,
    )

    print(f"Required capacity: {required_capacity}")
    print(f"Maximum energy:    {maximum_energy}")

    print("\nValid selections:")
    for result in valid:
        print(
            f"{result['bit_string']}: "
            f"machines={result['machines']}, "
            f"capacity={result['capacity']}, "
            f"energy={result['energy']}"
        )

    best = choose_lowest_energy(valid)

    print("\nLowest-energy valid selection:")
    print(best)


if __name__ == "__main__":
    main()
```

Run:

```bash
python practical/machine_selection.py
```

Expected result:

```text
Valid selections:
101: machines=['A', 'C'], capacity=7, energy=7
110: machines=['B', 'C'], capacity=9, energy=10

Lowest-energy valid selection:
{'bit_string': '101', 'machines': ['A', 'C'],
 'capacity': 7, 'energy': 7}
```

## Quantum-search direction

For a quantum search experiment, the oracle should implement the constraint:

```python
capacity(candidate) >= required_capacity
and energy(candidate) <= maximum_energy
```

The oracle should phase-mark both `101` and `110`, rather than receiving either value as a predefined target.

The Grover workflow would be:

```text
Prepare all eight machine combinations
                ↓
Compute capacity and energy reversibly
                ↓
Phase-mark valid combinations
                ↓
Uncompute temporary values
                ↓
Apply the Grover diffuser
                ↓
Measure likely valid combinations
                ↓
Validate and rank results classically
```

Basic Grover search finds valid candidates. It does not automatically choose the lowest-energy valid candidate. The classical application can rank measured valid candidates, or a more advanced minimum-finding or optimization approach can encode the objective.

## Why keep the classical solver?

The classical reference solver is essential because it:

- Defines the expected valid solution set.
- Detects oracle and bit-ordering mistakes.
- Provides a performance and accuracy baseline.
- Validates measured quantum candidates.
- Makes it explicit whether the problem is search or optimization.

For only three machines, classical enumeration is much simpler and faster. The purpose of the quantum version is to learn problem encoding, reversible constraint evaluation, multiple-solution Grover behavior, and hybrid result processing.

---

# Key concepts learned

## Counts are not confidence scores

A result such as:

```text
{'00': 504, '11': 496}
```

means that 1,000 circuit executions produced `00` 504 times and `11` 496 times. It does not mean the circuit is 50.4% confident that `00` is the uniquely correct answer.

## Amplitudes and probabilities differ

Quantum gates transform complex amplitudes. Measurement probabilities are squared amplitude magnitudes. Relative phase can affect future interference even when immediate probabilities are unchanged.

## Quantum algorithms require result interpretation

A quantum routine normally returns sampled data:

```python
counts = {
    "101": 4727,
    "001": 42,
    "111": 43,
}
```

Classical code ranks results, validates candidates, and returns an application-level answer.

## Simulation is not quantum advantage

Qiskit Aer uses a classical computer to simulate the quantum circuit. Simulation is useful for learning, debugging, ideal-state inspection, and noise studies, but it does not demonstrate improved computational performance.

## Hardware changes the circuit

Logical gates may expand into many native operations. Restricted connectivity can add routing overhead. Circuit depth and two-qubit gate count are therefore important practical metrics.

---

# Recommended next steps

1. Add unit tests for bit ordering and target validation.
2. Run the configurable Grover search against every three-bit target.
3. Add restricted-connectivity transpilation and compare CX overhead.
4. Implement the classical machine-selection reference solver.
5. Build an educational oracle that marks both valid machine combinations.
6. Compare ideal, noisy, and transpiled machine-selection circuits.
7. Later, create separate repositories for:
   - Hybrid quantum time-series forecasting
   - Post-quantum cryptography and quantum-security research

## Useful commands

Compile-check the Python files:

```bash
python -m py_compile circuits/grover_configurable.py
python -m py_compile experiments/noisy_grover.py
python -m py_compile experiments/transpile.py
python -m py_compile practical/machine_selection.py
```

Run module-based experiments from the repository root:

```bash
python -m experiments.noisy_grover
python -m experiments.transpile
```

Run the basic circuits:

```bash
python circuits/random_bit.py
python circuits/bell_state.py
python circuits/ghz_state.py
python circuits/teleportation.py
python circuits/phase_interference.py
python circuits/grover_configurable.py 101
```

---

# Disclaimer

These experiments are intended for education and research. Small simulated examples do not imply that current quantum computers provide a practical advantage for production search, forecasting, optimization, or cryptographic attacks. Always compare a quantum experiment against an appropriate classical baseline and include data-loading, transpilation, noise, execution, sampling, and validation costs in the evaluation.
