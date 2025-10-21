import sys
import os
sys.stdout.reconfigure(encoding='utf-8')

# Qiskit imports
import qiskit
from qiskit.converters import circuit_to_dag, dag_to_circuit

# Other imports
import random

# Personal imports
from mutant_gen import *
from draw_circuits import drawOrigAndModCircuits
from mutators import CxDirecSwap, PauliTypeSwap, Delete

# Test circuit definition
qc = qiskit.QuantumCircuit(3)

qc.x(2)

qc.z(1)

qc.cx(2,1)

qc.y(0)

qc.cx(1,0)

qc.cx(1,2)


# Config definition
# num_mutations = 1 # Not used yet
num_mutants = 27
mutators = [CxDirecSwap(), PauliTypeSwap(), Delete()]
num = random.randint(1, num_mutants)

print(qc.data[0].name)

# mutant = generateMutant(qc, mutators[0], 2)

# drawOrigAndModCircuits(qc, [mutant])

mutants = generateRandomMutants(qc, mutators, num_mutants, rand_dist=False, debug=True)

mutant_names = ['CxSwap', 'PauliSwap', 'Delete']
for list, name in zip(mutants, mutant_names):
    drawOrigAndModCircuits(qc, list, name)



# print([method_name for method_name in dir(dag)
#                   if callable(getattr(dag, method_name))])