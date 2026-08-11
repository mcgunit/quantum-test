import argparse
import math

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


NUMBER_OF_QUBITS = 3


def validate_target(target: str) -> None:
    """Validate a three-bit target such as 000, 010, or 101."""

    if len(target) != NUMBER_OF_QUBITS:
        raise ValueError(
            f"Target must contain exactly {NUMBER_OF_QUBITS} bits."
        )

    if any(bit not in "01" for bit in target):
        raise ValueError("Target may contain only 0 and 1.")


def target_to_qubit_values(target: str) -> list[int]:
    """
    Convert Qiskit's displayed bit order into qubit-index order.

    Qiskit displays measurement results as:

        q2 q1 q0

    For example:

        target = "101"

    means:

        q2 = 1
        q1 = 0
        q0 = 1

    Reversing the string produces values indexed as q0, q1, q2.
    """

    return [int(bit) for bit in reversed(target)]


def apply_controlled_phase_flip(circuit: QuantumCircuit) -> None:
    """
    Change the phase of |111>.

    A controlled-controlled-Z operation is constructed using:

        H on q2
        CCX with q0 and q1 controlling q2
        H on q2
    """

    circuit.h(2)
    circuit.ccx(0, 1, 2)
    circuit.h(2)


def apply_oracle(circuit: QuantumCircuit, target: str) -> None:
    """
    Mark the supplied target by changing its phase.

    Any target bit containing 0 is temporarily changed to 1.
    This maps the target onto |111>.

    The phase of |111> is then flipped, after which the temporary
    X gates are reversed.
    """

    qubit_values = target_to_qubit_values(target)

    # Map the configured target onto |111>.
    for qubit, desired_value in enumerate(qubit_values):
        if desired_value == 0:
            circuit.x(qubit)

    apply_controlled_phase_flip(circuit)

    # Undo the temporary mapping.
    for qubit, desired_value in enumerate(qubit_values):
        if desired_value == 0:
            circuit.x(qubit)


def apply_diffuser(circuit: QuantumCircuit) -> None:
    """Apply Grover's inversion-around-the-average operation."""

    circuit.h(range(NUMBER_OF_QUBITS))
    circuit.x(range(NUMBER_OF_QUBITS))

    apply_controlled_phase_flip(circuit)

    circuit.x(range(NUMBER_OF_QUBITS))
    circuit.h(range(NUMBER_OF_QUBITS))


def calculate_iterations(number_of_qubits: int) -> int:
    """
    Calculate an appropriate number of Grover iterations for one target.

    For N possible states and one solution:

        iterations ≈ pi/4 * sqrt(N)
    """

    number_of_states = 2**number_of_qubits

    return math.floor(
        math.pi / 4 * math.sqrt(number_of_states)
    )


def build_grover_circuit(
    target: str,
    iterations: int,
) -> QuantumCircuit:
    """Build a configurable three-qubit Grover circuit."""

    validate_target(target)

    circuit = QuantumCircuit(
        NUMBER_OF_QUBITS,
        NUMBER_OF_QUBITS,
    )

    # Create a uniform superposition of all eight candidates.
    circuit.h(range(NUMBER_OF_QUBITS))
    circuit.barrier(label="Prepare")

    for iteration in range(iterations):
        apply_oracle(circuit, target)
        circuit.barrier(label=f"Oracle {iteration + 1}")

        apply_diffuser(circuit)
        circuit.barrier(label=f"Diffuser {iteration + 1}")

    circuit.measure(
        range(NUMBER_OF_QUBITS),
        range(NUMBER_OF_QUBITS),
    )

    return circuit


def run_grover_search(
    target: str,
    shots: int = 1000,
    iterations: int | None = None,
) -> dict[str, int]:
    """
    Run Grover search and return raw measurement counts.

    This function is the interface that another Python application
    could import and call.
    """

    validate_target(target)

    if shots <= 0:
        raise ValueError("Shots must be greater than zero.")

    if iterations is None:
        iterations = calculate_iterations(NUMBER_OF_QUBITS)

    if iterations < 0:
        raise ValueError("Iterations cannot be negative.")

    circuit = build_grover_circuit(
        target=target,
        iterations=iterations,
    )

    simulator = AerSimulator()

    result = simulator.run(
        circuit,
        shots=shots,
    ).result()

    return result.get_counts()


def print_results(
    target: str,
    counts: dict[str, int],
) -> None:
    """Print measured candidates and probabilities."""

    total = sum(counts.values())

    print("\nMeasured probabilities:")

    for state, count in sorted(
        counts.items(),
        key=lambda item: item[1],
        reverse=True,
    ):
        probability = count / total
        marker = " <-- target" if state == target else ""

        print(
            f"  {state}: {count:4d} shots, "
            f"{probability:6.2%}{marker}"
        )

    best_candidate = max(counts, key=counts.get)
    target_count = counts.get(target, 0)
    target_probability = target_count / total

    print(f"\nBest candidate: {best_candidate}")
    print(
        f"Target probability: "
        f"{target_count}/{total} "
        f"({target_probability:.2%})"
    )

    if best_candidate == target:
        print("Search successful.")
    else:
        print("Search unsuccessful.")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a configurable three-qubit Grover search."
    )

    parser.add_argument(
        "target",
        help="Three-bit target such as 000, 010, or 101.",
    )

    parser.add_argument(
        "--shots",
        type=int,
        default=1000,
        help="Number of circuit executions. Default: 1000",
    )

    parser.add_argument(
        "--iterations",
        type=int,
        default=None,
        help=(
            "Number of Grover iterations. "
            "Default: calculate automatically."
        ),
    )

    parser.add_argument(
        "--show-circuit",
        action="store_true",
        help="Display the generated quantum circuit.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_arguments()

    try:
        validate_target(args.target)

        if args.shots <= 0:
            raise ValueError("Shots must be greater than zero.")

        if args.iterations is None:
            iterations = calculate_iterations(NUMBER_OF_QUBITS)
        else:
            iterations = args.iterations

        if iterations < 0:
            raise ValueError("Iterations cannot be negative.")

    except ValueError as error:
        raise SystemExit(f"Error: {error}") from error

    circuit = build_grover_circuit(
        target=args.target,
        iterations=iterations,
    )

    print(f"Target: {args.target}")
    print(f"Qubits: {NUMBER_OF_QUBITS}")
    print(f"Candidates: {2**NUMBER_OF_QUBITS}")
    print(f"Grover iterations: {iterations}")
    print(f"Shots: {args.shots}")

    if args.show_circuit:
        print("\nCircuit:")
        print(circuit.draw(fold=120))

    simulator = AerSimulator()

    result = simulator.run(
        circuit,
        shots=args.shots,
    ).result()

    counts = result.get_counts()

    print_results(args.target, counts)


if __name__ == "__main__":
    main()