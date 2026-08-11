from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error

from circuits.grover_configurable import (
    NUMBER_OF_QUBITS,
    build_grover_circuit,
    calculate_iterations,
)


TARGET = "101"

# Used for the detailed ideal/noisy comparison and iteration comparison.
SHOTS = 5000

# Used for each run in the noise-level comparison.
NOISE_COMPARISON_SHOTS = 5000

# Repeat each noise configuration to reduce sampling variation.
NOISE_COMPARISON_REPETITIONS = 3


def create_noise_model(
    single_qubit_rate: float = 0.005,
    two_qubit_rate: float = 0.02,
    three_qubit_rate: float = 0.04,
    readout_0_to_1: float = 0.02,
    readout_1_to_0: float = 0.03,
) -> NoiseModel:
    """Create a configurable artificial noise model.

    The defaults are educational assumptions and do not represent a
    particular physical quantum computer.
    """

    rates = {
        "single_qubit_rate": single_qubit_rate,
        "two_qubit_rate": two_qubit_rate,
        "three_qubit_rate": three_qubit_rate,
        "readout_0_to_1": readout_0_to_1,
        "readout_1_to_0": readout_1_to_0,
    }

    for name, rate in rates.items():
        if not 0.0 <= rate <= 1.0:
            raise ValueError(f"{name} must be between 0.0 and 1.0.")

    noise_model = NoiseModel()

    noise_model.add_all_qubit_quantum_error(
        depolarizing_error(single_qubit_rate, 1),
        ["h", "x"],
    )

    noise_model.add_all_qubit_quantum_error(
        depolarizing_error(two_qubit_rate, 2),
        ["cx"],
    )

    noise_model.add_all_qubit_quantum_error(
        depolarizing_error(three_qubit_rate, 3),
        ["ccx"],
    )

    readout_error = ReadoutError(
        [
            [1.0 - readout_0_to_1, readout_0_to_1],
            [readout_1_to_0, 1.0 - readout_1_to_0],
        ]
    )
    noise_model.add_all_qubit_readout_error(readout_error)

    return noise_model


def run_circuit(
    circuit: QuantumCircuit,
    simulator: AerSimulator,
    shots: int,
) -> dict[str, int]:
    """Execute a circuit and return its measurement counts."""

    if shots <= 0:
        raise ValueError("Shots must be greater than zero.")

    result = simulator.run(circuit, shots=shots).result()
    return result.get_counts()


def get_target_probability(
    counts: dict[str, int],
    target: str,
) -> float:
    """Return the measured probability of the target state."""

    total = sum(counts.values())
    if total == 0:
        return 0.0

    return counts.get(target, 0) / total


def get_best_candidate(counts: dict[str, int]) -> str:
    """Return the most frequently measured bit string."""

    if not counts:
        raise ValueError("Measurement counts cannot be empty.")

    return max(counts, key=counts.get)


def print_summary(
    label: str,
    counts: dict[str, int],
    target: str,
) -> None:
    """Print candidates, counts, and measured probabilities."""

    total = sum(counts.values())
    target_probability = get_target_probability(counts, target)
    best_candidate = get_best_candidate(counts)

    print(f"\n{label}")
    print("-" * len(label))

    for state, count in sorted(
        counts.items(),
        key=lambda item: item[1],
        reverse=True,
    ):
        probability = count / total
        marker = " <-- target" if state == target else ""
        print(f"{state}: {count:4d} shots, {probability:6.2%}{marker}")

    print(f"\nBest candidate: {best_candidate}")
    print(f"Target probability: {target_probability:.2%}")


def compare_ideal_and_noisy() -> None:
    """Compare the normal Grover circuit with and without noise."""

    iterations = calculate_iterations(NUMBER_OF_QUBITS)
    circuit = build_grover_circuit(
        target=TARGET,
        iterations=iterations,
    )

    ideal_simulator = AerSimulator()
    noisy_simulator = AerSimulator(noise_model=create_noise_model())

    ideal_counts = run_circuit(circuit, ideal_simulator, SHOTS)
    noisy_counts = run_circuit(circuit, noisy_simulator, SHOTS)

    print(f"Target: {TARGET}")
    print(f"Shots per experiment: {SHOTS}")
    print(f"Grover iterations: {iterations}")
    print(f"Circuit depth: {circuit.depth()}")
    print(f"Gate counts: {dict(circuit.count_ops())}")

    print_summary("Ideal simulation", ideal_counts, TARGET)
    print_summary("Noisy simulation", noisy_counts, TARGET)

    ideal_probability = get_target_probability(ideal_counts, TARGET)
    noisy_probability = get_target_probability(noisy_counts, TARGET)
    absolute_loss = ideal_probability - noisy_probability
    relative_loss = (
        absolute_loss / ideal_probability
        if ideal_probability > 0
        else 0.0
    )

    print("\nNoise impact")
    print("------------")
    print(f"Ideal probability: {ideal_probability:.2%}")
    print(f"Noisy probability: {noisy_probability:.2%}")
    print(f"Absolute loss:      {absolute_loss:.2%}")
    print(f"Relative loss:      {relative_loss:.2%}")


def compare_iterations() -> None:
    """Compare zero through three Grover iterations."""

    ideal_simulator = AerSimulator()
    noisy_simulator = AerSimulator(noise_model=create_noise_model())

    print("\nIteration comparison")
    print("-" * 86)
    print(
        f"{'Iterations':>10} | "
        f"{'Depth':>5} | "
        f"{'Ideal':>8} | "
        f"{'Noisy':>8} | "
        f"{'Loss':>8} | "
        f"{'Noisy best':>10}"
    )
    print("-" * 86)

    for iterations in range(4):
        circuit = build_grover_circuit(
            target=TARGET,
            iterations=iterations,
        )

        ideal_counts = run_circuit(circuit, ideal_simulator, SHOTS)
        noisy_counts = run_circuit(circuit, noisy_simulator, SHOTS)

        ideal_probability = get_target_probability(ideal_counts, TARGET)
        noisy_probability = get_target_probability(noisy_counts, TARGET)
        probability_loss = ideal_probability - noisy_probability
        noisy_best_candidate = get_best_candidate(noisy_counts)

        print(
            f"{iterations:10d} | "
            f"{circuit.depth():5d} | "
            f"{ideal_probability:8.2%} | "
            f"{noisy_probability:8.2%} | "
            f"{probability_loss:8.2%} | "
            f"{noisy_best_candidate:>10}"
        )
        print(f"{'':10} | Gate counts: {dict(circuit.count_ops())}")


def average_target_probability(
    circuit: QuantumCircuit,
    simulator: AerSimulator,
    target: str,
    shots: int,
    repetitions: int,
) -> float:
    """Average the measured target probability across repeated runs."""

    if repetitions <= 0:
        raise ValueError("Repetitions must be greater than zero.")

    probabilities = []

    for _ in range(repetitions):
        counts = run_circuit(circuit, simulator, shots)
        probabilities.append(get_target_probability(counts, target))

    return sum(probabilities) / len(probabilities)


def compare_noise_levels() -> None:
    """Compare one and two iterations as the CCX error increases."""

    ccx_error_rates = [
        0.00,
        0.01,
        0.02,
        0.04,
        0.06,
        0.08,
        0.10,
        0.15,
        0.20,
        0.30,
        0.40,
    ]

    circuits = {
        iterations: build_grover_circuit(
            target=TARGET,
            iterations=iterations,
        )
        for iterations in (1, 2)
    }

    results = []

    print("\nCCX noise-level comparison")
    print("-" * 76)
    print(
        f"{'CCX error':>10} | "
        f"{'One iteration':>14} | "
        f"{'Two iterations':>14} | "
        f"{'Difference':>12} | "
        f"{'Preferred':>12}"
    )
    print("-" * 76)

    for ccx_error_rate in ccx_error_rates:
        noise_model = create_noise_model(
            single_qubit_rate=0.005,
            two_qubit_rate=0.02,
            three_qubit_rate=ccx_error_rate,
            readout_0_to_1=0.02,
            readout_1_to_0=0.03,
        )
        noisy_simulator = AerSimulator(noise_model=noise_model)

        probabilities = {}
        for iterations in (1, 2):
            probabilities[iterations] = average_target_probability(
                circuit=circuits[iterations],
                simulator=noisy_simulator,
                target=TARGET,
                shots=NOISE_COMPARISON_SHOTS,
                repetitions=NOISE_COMPARISON_REPETITIONS,
            )

        difference = probabilities[2] - probabilities[1]

        if probabilities[1] > probabilities[2]:
            preferred = "1 iteration"
        elif probabilities[2] > probabilities[1]:
            preferred = "2 iterations"
        else:
            preferred = "Equal"

        results.append(
            {
                "ccx_error_rate": ccx_error_rate,
                "one_iteration": probabilities[1],
                "two_iterations": probabilities[2],
                "difference": difference,
                "preferred": preferred,
            }
        )

        print(
            f"{ccx_error_rate:10.1%} | "
            f"{probabilities[1]:14.2%} | "
            f"{probabilities[2]:14.2%} | "
            f"{difference:+12.2%} | "
            f"{preferred:>12}"
        )

    crossover = next(
        (
            result
            for result in results
            if result["one_iteration"] > result["two_iterations"]
        ),
        None,
    )

    print("\nCrossover summary")
    print("-----------------")

    if crossover is None:
        print(
            "Two iterations remained better at every tested "
            "CCX error rate."
        )
    else:
        print(
            "One iteration first became better at the tested "
            f"CCX error rate of {crossover['ccx_error_rate']:.1%}."
        )
        print(f"One iteration: {crossover['one_iteration']:.2%}")
        print(f"Two iterations: {crossover['two_iterations']:.2%}")

    print(
        "\nNote: this is an approximate crossover based on finite sampling."
    )


def main() -> None:
    compare_ideal_and_noisy()
    compare_iterations()
    compare_noise_levels()


if __name__ == "__main__":
    main()
