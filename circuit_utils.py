from qiskit.circuit import QuantumCircuit

def findGateIdx(qc: QuantumCircuit, gate) -> list [int]:
    # Finds the index of a gate in the qc.data list
    return qc.data.index(gate)

def findGateNames(qc: QuantumCircuit) -> list [str]:
    # Finds the names of every gate in the circuit
    return [gate.operation.__dict__["_name"] for gate in qc.data]

def findGateQubitCount(qc: QuantumCircuit) -> list [int]:
    # Finds the number of qubits that each gate acts on
    return [len(gate.qubits) for gate in qc.data]