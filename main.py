import sys
import os
sys.stdout.reconfigure(encoding='utf-8')

# Qiskit imports
from qiskit.circuit.library import StatePreparation
from qiskit.exceptions import MissingOptionalLibraryError
from qiskit.circuit.library.phase_oracle import PhaseOracleGate
from qiskit.synthesis.boolean.boolean_expression import BooleanExpression
from qiskit.visualization import plot_histogram
from qiskit import QuantumCircuit
from qiskit_algorithms import Grover, AmplificationProblem
from qiskit.primitives import StatevectorSampler

# Personal imports
from mutators import NoMut, CxDirecSwap, PauliTypeSwap, Delete
from timeFncCall import timeFncCall
from equivalence import equivalenceCheck
from mutant_generation import *


# Statistical parameters
alpha = 0.01 # 0 < confidence_level < 1

cumulative_sum = 0



# Required max width of confidence interval
width_requirement = alpha

# Configuration
print_circuits = True
ideal = False
draw = False
no_mut = False
num_mutations = 1 # Not used yet
num_mutants = 36
mutator_names = []
mutators = []
shot_step = 100
max_shots = 10*shot_step

# Eventually refactor to a factory
if not no_mut:
    mutators = [Delete()]#[CxDirecSwap(), PauliTypeSwap(), Delete()]
else:
    mutators = [NoMut(), CxDirecSwap(), PauliTypeSwap(), Delete()]


if __name__ == "__main__":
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
    
    result = grover.amplify(problem)
    print(result.assignment)
        
    print(grover)

    # if result is not None:
    #     plot_histogram(result.circuit_results[0], filename="testhistogram")
    
    qc = grover.construct_circuit(problem, 5, measurement=True)

    qubits = len(qc.qubits)

    mutants = generateRandomMutants(qc, mutators, num_mutants, rand_dist=False, debug=False)
    sample_mutant: QuantumCircuit = mutants[0][0]

    equivalenceCheck(qc, sample_mutant, qubits, mutators, mutants, shot_step, max_shots, alpha, True)


    


    














"""
noisy_combined_probs = {}
    for key in ref_dict.keys():
        try:
            qc_count = noisy_qc_count[key]
        except Exception:
            qc_count = 0
        try:
            mutant_count = noisy_mutant_count[key]
        except Exception:
            mutant_count = 0
        noisy_combined_probs[key] = (qc_count + mutant_count)/(2*shots) # Two runs, qc & mutant


    # Null Hypothesis: Circuits are equivalent after mutation

    # Alternate Hypothesis: Circuits are different after mutation


    sum = 0
    for key in ref_dict.keys():
        try:
            qc_count = noisy_qc_count[key]
        except Exception:
            continue
        try:
            mutant_count = noisy_mutant_count[key]
        except Exception:
            continue
        temp_x = qc_count * math.log(noisy_qc_probs[key]/noisy_combined_probs[key])
        temp_y = mutant_count * math.log(noisy_mutant_probs[key]/noisy_combined_probs[key])
        sum += temp_x + temp_y
    sum *= 2


    out = chi2.logsf(sum, (2**qubits - 1))
    print(qc)
    print(sample_mutant)
    print(np.exp(out))"""