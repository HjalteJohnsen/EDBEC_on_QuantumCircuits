import os
import matplotlib.pyplot as plt
from qiskit.circuit import QuantumCircuit

directory_name = "test_directory"

def drawCircuit(qc: QuantumCircuit, format: str, filename: str = 'quantum_circuit'):
    match format:
        case 'mpl':
            qc.draw(output='mpl', filename=f"output_pictures/{directory_name}/{filename}.png")
        case 'text':
            qc.draw(output='text', filename=f"output_pictures/{directory_name}/{filename}.txt")

def drawCircuits(qcs: list[QuantumCircuit], format: str, filename: str = 'quantum_circuit'):
    for i, qc in enumerate(qcs):
        match format:
            case 'mpl':
                fig, ax = plt.subplots()
                qc.draw(output='mpl', filename=f"output_pictures/{directory_name}/{filename}_{i}.png", ax=ax)
                plt.close(fig)
            case 'text':
                qc.draw(output='text', filename=f"output_pictures/{directory_name}/{filename}_{i}.txt")

def drawOrigAndModCircuits(qc_orig: QuantumCircuit, qc_mod: list[QuantumCircuit], filename_prefix: str = ""):
    drawCircuit(qc_orig, 'mpl', filename=f'{filename_prefix}original_circuit')
    drawCircuits(qc_mod, 'mpl', filename=f'{filename_prefix}mutant_circuit')

if __name__ == "__main__":
    try:
        os.chdir("output_pictures")
        os.mkdir(directory_name)
        print(f"Directory '{directory_name}' created successfully.")
    except FileExistsError:
        print(f"Directory '{directory_name}' already exists.")
    except PermissionError:
        print(f"Permission denied: Unable to create '{directory_name}'.")
    except Exception as e:
        print(f"An error occurred: {e}")