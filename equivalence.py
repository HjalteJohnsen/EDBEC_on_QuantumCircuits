# Qiskit Imports
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime.fake_provider import FakeVigoV2

# Personal Imports
from utils import transpileAndRunCircuit, initDict
from abstract_mutation import AbstractMutation
from probability_utils import *
from draw_circuits import drawOrigAndMutCircuits, drawCircuit

# Other imports
from scipy.stats import chi2, norm

sim_ideal = AerSimulator()
sim_noise = AerSimulator.from_backend(FakeVigoV2())

def equivalenceCheck(
        qc: QuantumCircuit, mutant: QuantumCircuit, qubits: int,
        mutators: list [AbstractMutation], mutants: list [list [QuantumCircuit]],
        shot_step: int, max_shots: int, alpha, epsilon: float = 0.01,
        print_circuits: bool = False, draw: bool = False, ideal: bool = False
    ):
    # Refactor these dict initializations to list
    # Backwards compatibility: if caller passed `print_circuits` as positional
    # argument (old API), `epsilon` will be a bool. Shift it into `print_circuits`.
    if isinstance(epsilon, bool):
        print_circuits = epsilon
        epsilon = 0.01
    ref_dict = initDict(qubits)

    ideal_qc_count = initDict(qubits)
    ideal_mutant_count = initDict(qubits)
    ideal_qc_probs = initDict(qubits)
    ideal_mutant_probs = initDict(qubits)

    noisy_qc_count = initDict(qubits)
    noisy_mutant_count = initDict(qubits)
    noisy_qc_probs = initDict(qubits)
    noisy_mutant_probs = initDict(qubits)

    upper_quantile = norm.ppf((1-(alpha/2)))
    lower_quantile = -upper_quantile

    if print_circuits:
        print(qc)
        print(mutant)

    if draw:
        drawCircuit(qc, 'mpl', filename=f'original_circuit')
        for list, name in zip(mutants, [mutator.getName() for mutator in mutators]):
            drawOrigAndMutCircuits(list, name, 'mpl')

    # Ideal or noisy configuration
    if ideal:
        qc_probs = ideal_qc_probs
        mutant_probs = ideal_mutant_probs
    else:
        qc_probs = noisy_qc_probs
        mutant_probs = noisy_mutant_probs

    # Main program loop
    i = 0
    while(i*shot_step < max_shots):
        i += 1
        transpileAndRunCircuit(ideal_qc_count, noisy_qc_count, qc, sim_ideal, sim_noise, shot_step)
        transpileAndRunCircuit(ideal_mutant_count, noisy_mutant_count, mutant, sim_ideal, sim_noise, shot_step)

        computeSampleProb(ideal_qc_probs, ideal_qc_count, shot_step*i)
        computeSampleProb(ideal_mutant_probs, ideal_mutant_count, shot_step*i)

        computeSampleProb(noisy_qc_probs, noisy_qc_count, shot_step*i)
        computeSampleProb(noisy_mutant_probs, noisy_mutant_count, shot_step*i)

        # Choose counts corresponding to ideal/noisy mode
        if ideal:
            qc_counts = ideal_qc_count
            mutant_counts = ideal_mutant_count
        else:
            qc_counts = noisy_qc_count
            mutant_counts = noisy_mutant_count

        # total shots so far per circuit
        total_shots = shot_step * i

        # Euclidean-distance based equivalence test (Wellek 2010 style)
        res = euclidean_equivalence_test(qc_counts, mutant_counts, total_shots, total_shots, epsilon, alpha)

        if res['equivalent']:
            print(f"Euclidean D={res['D']:.6f}, SE={res['SE']:.6f}, z={res['z']}, alpha={alpha}, epsilon={epsilon}, Equivalent: {res['equivalent']}")
            return res
        if (not res['equivalent']) and ((i+1)*shot_step >= max_shots):
            print(f"The circuit was functionally altered by the mutation! D={res['D']:.6f} >= {epsilon}")
            return res
    # By this point, we are out of the while loop and the circuits are either equivalent or not