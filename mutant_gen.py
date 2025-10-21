from qiskit.converters import circuit_to_dag, dag_to_circuit
from mutators import *
from gate_mod import mutateGate
from utils import findEligibleMutatorCount, findGateCount

import random
import math
from qiskit import QuantumCircuit

def generateMutant(circuit: QuantumCircuit, mutator: AbstractMutation,
                   gate_num: int, debug: bool = False):

    if debug:
        print(f"Selected gate number: {gate_num}\n\n")

    return dag_to_circuit(mutateGate(circuit, mutator, gate_num=gate_num))

def generateXMutants(circuit: QuantumCircuit, mutator: AbstractMutation,
                     num_mutants: int, gate_limit: int, debug: bool = False):
    output = [generateMutant(circuit, mutator, random.randint(1, gate_limit), debug=debug) for _ in range(num_mutants)]

    if debug:
        print(f"Gate limit is: {gate_limit}\n\n")

    return output

def generateAllMutants(circuit: QuantumCircuit, mutators: list[AbstractMutation],
                       num_mutants: list[int], gate_limits: dict, debug: bool = False):
    
    output = [generateXMutants(circuit, mutators[i], num_mutants[i], gate_limits[mutators[i]], debug=debug) for i in range(len(mutators))]

    if debug:
        #print(f"\n\n")
        pass

    return output 

def generateRandomMutants(circuit: QuantumCircuit, mutators: list[AbstractMutation], num_total_mutants: int, rand_dist: bool = True, debug: bool = False):
    remaining_mutant_count = num_total_mutants
    mutant_counts = []

    # If random distribution of mutants is chosen, 
    # generate a random count of each type of mutant
    if rand_dist:
        for _ in range(len(mutators)):
            if remaining_mutant_count-1 == 0:
                addition = 1
            else:
                addition = remaining_mutant_count-1
            rand_int = random.randint(1, addition)
            mutant_counts.append(rand_int)
            remaining_mutant_count -= rand_int

    # Else evenly distribute mutants to within rounding error
    else:
        count_round_down = math.floor(num_total_mutants / len(mutators))
        count_round_up = math.ceil(num_total_mutants / len(mutators))

        for i in range(len(mutators)-1):
            mutant_counts.append(count_round_down)

        mutant_counts.append(count_round_up)

    return generateAllMutants(circuit, mutators, mutant_counts, findEligibleMutatorCount(findGateCount(circuit, debug=debug), mutators, debug=debug), debug=debug)