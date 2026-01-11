from qiskit.circuit import QuantumCircuit
from qiskit.converters import circuit_to_dag, dag_to_circuit
from qiskit.dagcircuit import DAGCircuit
from abstract_mutation import AbstractMutation
from qiskit import QuantumCircuit

def mutateGate(qc: QuantumCircuit, mutation: AbstractMutation, gate_num: int) -> DAGCircuit:
        # qc: Circuit to modify
        # gate: Index in qc.data of the gate to modify
        # new_target: New target qubit index

        # Decompose composed gates to make mutations operate on primitive gates
        # do a few passes of decomposition to expand nested composed instructions
        try:
            qc_decomposed = qc
            # Only decompose if the mutation is not NoMut
            # This preserves the original gate types for non-mutating cases
            from mutators import NoMut
            if not isinstance(mutation, NoMut):
                for _ in range(5):
                    qc_decomposed = qc_decomposed.decompose()
        except Exception:
            qc_decomposed = qc

        # Define the DAG of original (decomposed) circuit
        qc_dag = circuit_to_dag(qc_decomposed)

        # Create a variable to build the modified DAG into
        qc_mod_dag: DAGCircuit = DAGCircuit()

        # Copy the quantum registers over to new DAG (preserve names)
        for reg_name in qc_dag.qregs:
            qc_mod_dag.add_qreg(qc_dag.qregs[reg_name])

        # Copy the classical registers over, if they exist
        for reg_name in qc_dag.cregs:
            qc_mod_dag.add_creg(qc_dag.cregs[reg_name])
        

        # Loop through all nodes in the original DAG
        # Apply mutation when applicable and add to output DAG
        counter = {"i": 0}
        for node in qc_dag.topological_op_nodes():
            mutation.mutate(node, qc_mod_dag, gate_num, counter)

        return qc_mod_dag