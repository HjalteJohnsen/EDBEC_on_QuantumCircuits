import sys
import os
sys.stdout.reconfigure(encoding='utf-8')

# Qiskit imports

from qiskit.visualization import plot_histogram
from qiskit import QuantumCircuit


# Personal imports
from mutators import NoMut, CxDirecSwap, PauliTypeSwap, Delete
from draw_circuits import drawCircuit
from timeFncCall import timeFncCall
from equivalence import equivalenceCheck
from mutant_generation import *
from utils import groverExampleCircuit


# Statistical parameters
alpha = 0.01 # 0 < confidence_level < 1

cumulative_sum = 0

# Configuration
print_circuits = False
ideal = False
draw = True
no_mut = True
use_grover = False
init_state_analysis = False
num_mutations = 1 # Not used yet
num_mutants = 100
mutator_names = []
mutators = []
shot_step = 5000
max_shots = 25*shot_step

# Eventually refactor to a factory
if not no_mut:
    mutators = [Delete()]#[CxDirecSwap(), PauliTypeSwap(), Delete()]
else:
    mutators = [NoMut(), CxDirecSwap(), PauliTypeSwap(), Delete()]


if __name__ == "__main__":

    if use_grover:
        qc = groverExampleCircuit()
    else:
        qc = QuantumCircuit(5)
        qc.x(2)
        qc.h(3)
        qc.cx(3,4)
        qc.z(4)
        qc.cx(4,1)
        qc.cx(2,3)
        qc.y(0)
        qc.cx(0,2)
        qc.measure_all()
    
    if draw:
        drawCircuit(qc, 'mpl', filename=f'initial_circuit')
    
    qubits = len(qc.qubits)

    mutants = generateMutants(qc, mutators, num_mutants, rand_dist=False, debug=False)
    
    # Define dictionary to collect how many of the mutants of each type
    # were found equivalent
    equivalence_results = dict()

    i = 0

    for mutant_list in mutants:
        i += 1
        counter = 0
        for mutant in mutant_list:
            if equivalenceCheck(qc, mutant, qubits, mutators, mutants, shot_step, max_shots, alpha, print_circuits = print_circuits)['equivalent']:
                counter += 1
        equivalence_results[mutators[i-1].getName()] = (counter, len(mutant_list))

    print(equivalence_results)