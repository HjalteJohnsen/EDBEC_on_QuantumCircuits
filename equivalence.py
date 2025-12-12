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
        shot_step: int, max_shots: int, alpha,
        print_circuits: bool = False, draw: bool = False, ideal: bool = False
    ):
    # Refactor these dict initializations to list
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
    terminate = False
    i = 0
    while((not terminate) and (i*shot_step < max_shots)):
        i += 1
        transpileAndRunCircuit(ideal_qc_count, noisy_qc_count, qc, sim_ideal, sim_noise, shot_step)
        transpileAndRunCircuit(ideal_mutant_count, noisy_mutant_count, mutant, sim_ideal, sim_noise, shot_step)

        computeSampleProb(ideal_qc_probs, ideal_qc_count, shot_step*i)
        computeSampleProb(ideal_mutant_probs, ideal_qc_count, shot_step*i)

        computeSampleProb(noisy_qc_probs, noisy_qc_count, shot_step*i)
        computeSampleProb(noisy_mutant_probs, noisy_mutant_count, shot_step*i)

        
        for key in ref_dict.keys():
            try:
                qc_proportion = qc_probs[key]
            except KeyError:
                qc_proportion = 0
            try:
                mutant_proportion = mutant_probs[key]
            except KeyError:
                mutant_proportion = 0

            wald_SE = waldSE(qc_proportion, mutant_proportion, shot_step) # Its really 'i' * shots
            lower_confidence_bound = (qc_proportion - mutant_proportion) + lower_quantile * wald_SE
            upper_confidence_bound = (qc_proportion - mutant_proportion) + upper_quantile * wald_SE

            prob_eq = checkProbabilityEquivalence(lower_confidence_bound, upper_confidence_bound)

            print(f"key: {key} [{lower_confidence_bound}, {upper_confidence_bound}], alpha: {alpha}, Equivalence: {prob_eq}")

            terminate = not (terminate or prob_eq)

            if not terminate:
                print(f"The circuit was functionally altered by the mutation!\nKey: {key} [{lower_confidence_bound}, {upper_confidence_bound}], alpha: {alpha}")
        if not terminate:
            break
    # By this point, we are out of the while loop and the circuits are either equivalent or not