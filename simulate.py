from qiskit import QuantumCircuit, transpile
from qiskit.visualization import plot_histogram


# Noise Free simulation
def ideal_sim(transpiled_qc, shots: int, sim_ideal, plot: bool = False, debug: bool = False):
    res_ideal = sim_ideal.run(transpiled_qc, shots=shots).result()

    counts_ideal = res_ideal.get_counts(0)

    if plot:
        plot_histogram(data=counts_ideal, figsize=(6,4), title="Test ideal", filename="Test_histogram_ideal")
    
    if debug:
        print(f"Ideal: {counts_ideal}")

    return counts_ideal

# Noisy simulation
def noisy_sim(transpiled_qc, shots: int, sim_noise, plot: bool = False, debug: bool = False):
    res_noise = sim_noise.run(transpiled_qc, shots=shots).result()
    counts_noise = res_noise.get_counts(0)
    
    if plot:
        plot_histogram(data=counts_noise, figsize=(6, 4), title="Test noise", filename="Test_histogram_noise")
    
    if debug:
        print(f"Noise: {counts_noise}")
    return counts_noise