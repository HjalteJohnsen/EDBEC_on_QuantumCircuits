from mutators import *
from qiskit import QuantumCircuit

def findGateCount(circuit: QuantumCircuit, debug: bool = False) -> dict:
    accs = {'x': 0, 'y': 0, 'z': 0, 'h': 0, 'cx': 0}
    for gate in circuit.data:
        accs[f"{gate.name}"] += 1
    
    if debug:
        print(f"Accs is: {accs}\n\n")

    return accs

def findEligibleMutatorCount(gate_counts: dict, mutators: list[AbstractMutation], debug: bool = False) -> dict:
    eligible_counts = {}
    for mutator in mutators:
        match mutator:
            case CxDirecSwap():
                eligible_counts[mutator] = gate_counts['cx']
            case PauliTypeSwap():
                eligible_counts[mutator] = gate_counts['x'] + gate_counts['y'] + gate_counts['z']
            case Delete():
                eligible_counts[mutator] = sum(gate_counts.values())
    
    if debug:
        print(f"Eligible_counts is: {eligible_counts}\n\n")

    return eligible_counts