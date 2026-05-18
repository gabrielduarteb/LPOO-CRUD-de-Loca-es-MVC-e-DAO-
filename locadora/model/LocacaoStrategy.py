from abc import ABC, abstractmethod


class CalculoLocacaoStrategy(ABC):
    @abstractmethod
    def calcular_diarias(self, veiculo, dias: int) -> float:
        pass


class CalculoPadraoStrategy(CalculoLocacaoStrategy):
    def calcular_diarias(self, veiculo, dias):
        return (veiculo.taxa_diaria * dias) + veiculo.valor_seguro


class CalculoVIPStrategy(CalculoLocacaoStrategy):
    def calcular_diarias(self, veiculo, dias):
        return ((veiculo.taxa_diaria * dias) * 0.8) + veiculo.valor_seguro
