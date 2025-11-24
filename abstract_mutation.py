from abc import ABC, abstractmethod

class AbstractMutation(ABC):
    @abstractmethod
    def mutate(self, node, qc_mod_dag, gate_num, count) -> None:
        pass