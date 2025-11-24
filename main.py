import sys
import os
# sys.stdout.reconfigure(encoding='utf-8')

# Qiskit imports
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime.fake_provider import FakeVigoV2

# Other imports
import random
from itertools import repeat
from math import log

# Personal imports
from mutant_generation import *
from draw_circuits import drawOrigAndMutCircuits, drawCircuit
from mutators import NoMut, CxDirecSwap, PauliTypeSwap, Delete
from timeFncCall import timeFncCall
from probability_utils import *
from utils import transpileAndRunCircuit, printSampleProb, printCircuitCounts



# Global declarations
# Simulator declaration
sim_ideal = AerSimulator()
sim_noise = AerSimulator.from_backend(FakeVigoV2())

# Statistical parameters
confidence_level = 0 # 0 < confidence_level < 1
alpha = confidence_level / 2
beta = confidence_level / 2

cumulative_sum = 0

# Config definition
draw = False

no_mut = False
num_mutations = 1 # Not used yet
num_mutants = 36

mutant_names = []
mutators = []

shots = 10000

# a = log((beta/(1-alpha)))
# b = log(((1-beta)/alpha))



if not no_mut:
    mutant_names = ['CxSwap', 'PauliSwap', 'Delete']
    mutators = [CxDirecSwap(), PauliTypeSwap(), Delete()]
else:
    mutant_names.append('NoMut')
    mutators = [NoMut(), CxDirecSwap(), PauliTypeSwap(), Delete()]

def initDict():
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


if __name__ == "__main__":
    # Test circuit definition

    qubits = 3

    qc = QuantumCircuit(qubits)

    qc.x(2)

    qc.z(1)

    qc.cx(2,1)

    qc.y(0)

    qc.cx(1,0)

    qc.cx(1,2)

    qc.measure_all()



    mutants = generateRandomMutants(qc, mutators, num_mutants, rand_dist=False, debug=False)
    sample_mutant: QuantumCircuit = mutants[0][0]



    if draw:
        drawCircuit(qc, 'mpl', filename=f'original_circuit')
        for list, name in zip(mutants, mutant_names):
            drawOrigAndMutCircuits(list, name, 'mpl')

    
    # ideal_qc_count, noisy_qc_count, ideal_mutant_count, noisy_mutant_count = dict()

    ideal_qc_count, noisy_qc_count = transpileAndRunCircuit(qc, sim_ideal, sim_noise, shots)
    ideal_mutant_count, noisy_mutant_count = transpileAndRunCircuit(sample_mutant, sim_ideal, sim_noise, shots)


    noisy_qc_probs = computeSampleProb(noisy_qc_count, shots)
    noisy_mutant_probs = computeSampleProb(noisy_mutant_count, shots)

    # Division by zero errors manifested as key errors
    # Compute likelyhood from both sides assuming 
    qc_log_likelyhood = computeLogLikelyhood(noisy_mutant_count, noisy_qc_probs)
    mutant_log_likelyhood = computeLogLikelyhood(noisy_qc_count, noisy_mutant_probs)

    # print(sample_mutant)



    # printSampleProb(noisy_qc_probs)

    printCircuitCounts(ideal_qc_count, ideal_mutant_count, noisy_qc_count, noisy_mutant_count)
    print()
    print(qc_log_likelyhood)
    print(mutant_log_likelyhood)

    # print(timeFncCall(lambda: ideal_sim(transpiled_ideal_qc, shots, sim_ideal), 1000))