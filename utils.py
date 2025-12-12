# Qiskit Imports
from qiskit import QuantumCircuit, transpile

# Other Imports
import math

# Personal Imports
from simulate import ideal_sim, noisy_sim
from mutators import *

def findGateCount(circuit: QuantumCircuit, debug: bool = False) -> dict:
    gates = ['x','y','z','h','cx']
    accs = {'I': len(circuit.data)-2,'x': 0, 'y': 0, 'z': 0, 'h': 0, 'cx': 0}
    for gate in circuit.data:
        if gate.name in gates:
            accs[f"{gate.name}"] += 1
    
    if debug:
        print(f"Accs is: {accs}\n\n")

    return accs

def findEligibleMutatorCount(gate_counts: dict, mutators: list[AbstractMutation], debug: bool = False) -> dict:
    eligible_counts = {}
    for mutator in mutators:
        match mutator:
            case NoMut():
                eligible_counts[mutator] = gate_counts['I']
            case CxDirecSwap():
                eligible_counts[mutator] = gate_counts['cx']
            case PauliTypeSwap():
                eligible_counts[mutator] = gate_counts['x'] + gate_counts['y'] + gate_counts['z']
            case Delete():
                eligible_counts[mutator] = sum(gate_counts.values())
    
    if debug:
        print(f"Eligible_counts is: {eligible_counts}\n\n")

    return eligible_counts

def transpileAndRunCircuit(ideal_storage_dict, noisy_storage_dict, qc, ideal_simulator, noisy_simulator, shots):
    transpiled_ideal_qc = transpile(qc, ideal_simulator)
    transpiled_noisy_qc = transpile(qc, noisy_simulator)

    ideal_qc_count = ideal_sim(transpiled_ideal_qc, shots, ideal_simulator)
    noisy_qc_count = noisy_sim(transpiled_noisy_qc, shots, noisy_simulator)

    for key in ideal_qc_count:
        ideal_storage_dict[key] += ideal_qc_count[key]
    for key in noisy_qc_count:
        noisy_storage_dict[key] += noisy_qc_count[key]

def printSampleProb(outputs: dict):
        for i in outputs:
            print(f"{i} has sample probability = {outputs[i]}")

def printCircuitCounts(ideal_qc_count, ideal_mutant_count, noisy_qc_count, noisy_mutant_count):
    print(f"Ideal non-mutated: {ideal_qc_count}\nIdeal mutated: {ideal_mutant_count}\n")
    print(f"Noisy non-mutated: {noisy_qc_count}\nNoisy mutated: {noisy_mutant_count}")

def initDict(qubits: int):
    keys = []
    for i in range(qubits):
        keys.append([])
        for j in range(2):
            if i <= 0:
                keys[i].append(str(j))
            else:
                for item in keys[i-1]:
                    keys[i].append(str(j) + item)

    return dict(zip(keys[-1], [0 for _ in range(2**qubits)]))