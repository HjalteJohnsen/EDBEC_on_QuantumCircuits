from abstract_mutation import AbstractMutation
from qiskit.dagcircuit import DAGCircuit
from qiskit.circuit.library import CXGate, XGate, YGate, ZGate
import random

class PauliTypeSwap(AbstractMutation):
    name = 'PauliSwap'

    def mutate(self, node, qc_mod_dag: DAGCircuit, gate_num, count):
        gatelist = ['x', 'y', 'z']

        # Accept either gate name strings or operation class names
        node_name = getattr(node, 'name', None)

        if node_name in gatelist:
            count["i"] = count["i"] + 1
            if count["i"] == gate_num:
                self.swapped = True
                usableGates = gatelist.copy()
                usableGates.remove(node_name)
                # pick uniformly from the remaining two
                selectedGateName = random.choice(usableGates)
                if selectedGateName == 'x':
                    qc_mod_dag.apply_operation_back(XGate(), qargs=node.qargs, cargs=node.cargs)
                elif selectedGateName == 'y':
                    qc_mod_dag.apply_operation_back(YGate(), qargs=node.qargs, cargs=node.cargs)
                else:
                    qc_mod_dag.apply_operation_back(ZGate(), qargs=node.qargs, cargs=node.cargs)
                return
            qc_mod_dag.apply_operation_back(node.op, qargs=node.qargs, cargs=node.cargs)
        else:
            qc_mod_dag.apply_operation_back(node.op, qargs=node.qargs, cargs=node.cargs)

class Delete(AbstractMutation):
    name = 'Delete'

    def mutate(self, node, qc_mod_dag: DAGCircuit, gate_num, count):
        count["i"] = count["i"] + 1
        if count["i"] == gate_num:
            self.deleted = True
            return
        qc_mod_dag.apply_operation_back(node.op, qargs=node.qargs, cargs=node.cargs)

class CxDirecSwap(AbstractMutation):
    name = 'CxSwap'

    def mutate(self, node, qc_mod_dag: DAGCircuit, gate_num, count):
        if node.name == 'cx':
            count["i"] = count["i"] + 1
            if count["i"] == gate_num:
                self.swapped = True
                qc_mod_dag.apply_operation_back(CXGate(), qargs=[node.qargs[1], node.qargs[0]])
                return
            qc_mod_dag.apply_operation_back(node.op, qargs=node.qargs, cargs=node.cargs)
        else:
            qc_mod_dag.apply_operation_back(node.op, qargs=node.qargs, cargs=node.cargs)

class NoMut(AbstractMutation):
    name = 'NoMut'
    
    def mutate(self, node, qc_mod_dag: DAGCircuit, gate_num, count):
        qc_mod_dag.apply_operation_back(node.op, qargs=node.qargs, cargs=node.cargs)