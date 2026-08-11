from qiskit import transpile

from circuits.grover_configurable import (
    build_grover_circuit,
)


TARGET = "101"
ITERATIONS = 2


def print_circuit_information(
    label: str,
    circuit,
) -> None:
    print(f"\n{label}")
    print("-" * len(label))
    print(f"Depth: {circuit.depth()}")
    print(f"Size: {circuit.size()}")
    print(f"Gate counts: {dict(circuit.count_ops())}")


def main() -> None:
    logical_circuit = build_grover_circuit(
        target=TARGET,
        iterations=ITERATIONS,
    )

    # A representative restricted gate basis.
    #
    # rz and sx represent single-qubit operations.
    # x is a complete bit flip.
    # cx is the only two-qubit gate.
    hardware_style_circuit = transpile(
        logical_circuit,
        basis_gates=["rz", "sx", "x", "cx"],
        optimization_level=3,
    )

    print(f"Target: {TARGET}")
    print(f"Grover iterations: {ITERATIONS}")

    print_circuit_information(
        "Logical circuit",
        logical_circuit,
    )

    print_circuit_information(
        "Hardware-style transpiled circuit",
        hardware_style_circuit,
    )

    print("\nTranspiled circuit")
    print("------------------")
    print(hardware_style_circuit.draw(fold=120))


if __name__ == "__main__":
    main()