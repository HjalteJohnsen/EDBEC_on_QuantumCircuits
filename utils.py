# Qiskit Imports
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import StatePreparation
from qiskit.exceptions import MissingOptionalLibraryError
from qiskit.circuit.library.phase_oracle import PhaseOracleGate
from qiskit.synthesis.boolean.boolean_expression import BooleanExpression
from qiskit_algorithms import Grover, AmplificationProblem
from qiskit.primitives import StatevectorSampler

# Other Imports
import math

# Personal Imports
from simulate import ideal_sim, noisy_sim
from mutators import *

def findGateCount(circuit: QuantumCircuit, debug: bool = False) -> dict:
    # Count gates in the original circuit before decomposition
    # This preserves Pauli gate counts (x, y, z) and avoids counting
    # the decomposed u/p gate representations
    gates = ['x','y','z','h','cx']
    accs = {'I': 0,'x': 0, 'y': 0, 'z': 0, 'h': 0, 'cx': 0}
    for gate in circuit.data:
        gate_name = gate.operation.name
        if gate_name in gates:
            accs[f"{gate_name}"] += 1
        elif gate_name not in ('barrier', 'measure'):  # Skip non-gate instructions
            accs['I'] += 1
    
    if debug:
        print(f"Accs is: {accs}\n\n")

    return accs

def findEligibleMutatorCount(gate_counts: dict, mutators: list[AbstractMutation], debug: bool = False) -> dict:
    eligible_counts = {}
    for mutator in mutators:
        key = mutator.getName()
        match mutator:
            case NoMut():
                # NoMut can work on any gate, so count all gates
                eligible_counts[key] = sum(gate_counts.values())
            case CxDirecSwap():
                eligible_counts[key] = gate_counts['cx']
            case PauliTypeSwap():
                eligible_counts[key] = gate_counts['x'] + gate_counts['y'] + gate_counts['z']
            case Delete():
                eligible_counts[key] = sum(gate_counts.values())
    
    if debug:
        print(f"Eligible_counts is: {eligible_counts}\n\n")

    return eligible_counts

def transpileAndRunCircuit(ideal_storage_dict, noisy_storage_dict, qc, ideal_simulator, noisy_simulator, shots):
    # Create copies and add measurements if not already present
    qc_ideal = qc.copy()
    qc_noisy = qc.copy()
    
    if len(qc_ideal.get_instructions('measure')) == 0:
        qc_ideal.measure_all()
    if len(qc_noisy.get_instructions('measure')) == 0:
        qc_noisy.measure_all()
    
    transpiled_ideal_qc = transpile(qc_ideal, ideal_simulator)
    transpiled_noisy_qc = transpile(qc_noisy, noisy_simulator)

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

def groverExampleCircuit():
    # Test grover circuit definition

    # qc = QuantumCircuit(qubits)

    # qc.append(StatePreparation('111'), [0, 1, 2])

    # Found on: https://qiskit-community.github.io/qiskit-algorithms/tutorials/07_grover_examples.html
    # Visited: 10/12/2025

    input_3sat_instance = """
        c example DIMACS-CNF 3-SAT
        p cnf 3 5
        -1 -2 -3 0
        1 -2 3 0
        1 2 -3 0
        1 -2 -3 0
        -1 2 3 0
        """


    oracle = None
    
    oracle = PhaseOracleGate(BooleanExpression.from_dimacs(input_3sat_instance).expression)
    
    problem = None
    
    problem = AmplificationProblem(oracle)

    grover = Grover(sampler=StatevectorSampler())

    return grover.construct_circuit(problem, 5, measurement=True)