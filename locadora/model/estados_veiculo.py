from abc import ABC, abstractmethod


class VeiculoState(ABC):
    def __init__(self, veiculo):
        self.veiculo = veiculo

    @property
    def veiculo(self):
        return self.__veiculo

    @veiculo.setter
    def veiculo(self, valor):
        self.__veiculo = valor

    @abstractmethod
    def alugar(self): pass

    @abstractmethod
    def devolver(self): pass

    @abstractmethod
    def enviar_manutencao(self): pass


class DisponivelState(VeiculoState):
    def alugar(self):
        print(f"Sucesso! O veículo {self.veiculo.placa} agora está alugado.")
        self.veiculo.estado_atual = AlugadoState(self.veiculo)

    def devolver(self):
        print("Erro: O veículo já está no pátio.")

    def enviar_manutencao(self):
        print(f"Veículo {self.veiculo.placa} retido para manutenção.")
        self.veiculo.estado_atual = ManutencaoState(self.veiculo)


class AlugadoState(VeiculoState):
    def alugar(self):
        print(f"Reserva negada. Veículo {self.veiculo.placa} já está alugado.")

    def devolver(self):
        print(f"Devolução registrada. Veículo {self.veiculo.placa} retorna ao pátio.")
        self.veiculo.estado_atual = DisponivelState(self.veiculo)

    def enviar_manutencao(self):
        print("Erro: veículo está com um cliente.")


class ManutencaoState(VeiculoState):
    def alugar(self):
        print(f"Veículo {self.veiculo.placa} não está apto.")

    def devolver(self):
        print("Reparos concluídos. Veículo disponível.")
        self.veiculo.estado_atual = DisponivelState(self.veiculo)

    def enviar_manutencao(self):
        print("Veículo já está em manutenção.")
