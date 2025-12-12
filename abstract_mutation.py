from abc import ABC, abstractmethod

class AbstractMutation(ABC):
    name = ''

    @abstractmethod
    def mutate(self, node, qc_mod_dag, gate_num, count) -> None:
        pass

    def getName(self):
        return self.name