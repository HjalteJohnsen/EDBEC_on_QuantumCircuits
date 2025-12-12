from qiskit.circuit import QuantumCircuit
from qiskit.converters import circuit_to_dag
from qiskit.dagcircuit import DAGCircuit
from abstract_mutation import AbstractMutation

def mutateGate(qc: QuantumCircuit, mutation: AbstractMutation, gate_num: int) -> DAGCircuit:
        # qc: Circuit to modify
        # gate: Index in qc.data of the gate to modify
        # new_target: New target qubit index

        # Define the DAG of original circuit
        qc_dag = circuit_to_dag(qc)

        # Create a variable to build the modified DAG into
        qc_mod_dag: DAGCircuit = DAGCircuit()

        # Copy the qubits over to new circuit
        qc_mod_dag.add_qreg(qc_dag.qregs['q'])

        # Copy the classical registers over, if they exist
        for i in qc_dag.cregs:
            qc_mod_dag.add_creg(qc_dag.cregs[i])
        

        # Loop through all nodes in the original DAG
        # Apply mutation when applicable and add to output DAG
        # Unknown order of nodes! Could lead to indexing issues
        counter = {"i": 0}
        for node in qc_dag.topological_op_nodes():
            mutation.mutate(node, qc_mod_dag, gate_num, counter)

        return qc_mod_dag