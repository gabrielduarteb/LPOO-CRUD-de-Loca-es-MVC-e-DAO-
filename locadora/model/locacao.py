from datetime import date, datetime
from enum import Enum
from .veiculo import Veiculo
from .ExcecoesPersonalizadas import DataInvalidaError
from .LocacaoStrategy import CalculoLocacaoStrategy, CalculoPadraoStrategy


class StatusLocacao(Enum):
    RESERVADO = "reservado"
    LOCADO    = "locado"
    DEVOLVIDO = "devolvido"
    CANCELADO = "cancelado"


class Locacao:
    def __init__(
        self,
        veiculo: Veiculo,
        data_inicio: date = None,
        data_fim: date = None,
        estrategia: CalculoLocacaoStrategy = None,
        status: StatusLocacao = StatusLocacao.RESERVADO,
        locacao_id: int = None,
    ):
        self.__data_inicio = None
        self.__data_fim = None

        if estrategia is None:
            estrategia = CalculoPadraoStrategy()
        if data_inicio is None:
            data_inicio = datetime.now().date()

        self.locacao_id  = locacao_id
        self.veiculo     = veiculo
        self.data_inicio = data_inicio
        self.data_fim    = data_fim
        self.estrategia  = estrategia
        self.status      = status

    @property
    def veiculo(self):
        return self.__veiculo

    @veiculo.setter
    def veiculo(self, obj: Veiculo):
        if obj is None:
            raise Exception("Veiculo obrigatorio!")
        self.__veiculo = obj

    @property
    def data_inicio(self):
        return self.__data_inicio

    @data_inicio.setter
    def data_inicio(self, data_inicio: date):
        if data_inicio is None:
            raise DataInvalidaError("Data de inicio e obrigatoria!")
        if self.__data_fim is not None and data_inicio > self.__data_fim:
            raise DataInvalidaError("Data de inicio nao pode ser posterior a data de fim.")
        self.__data_inicio = data_inicio

    @property
    def data_fim(self):
        return self.__data_fim

    @data_fim.setter
    def data_fim(self, data_fim: date):
        if data_fim is not None and self.__data_inicio is not None and self.__data_inicio > data_fim:
            raise DataInvalidaError("Data de inicio nao pode ser posterior a data de fim.")
        self.__data_fim = data_fim

    def calcular_valor_locacao(self) -> float:
        fim = self.__data_fim if self.__data_fim else date.today()
        dias = (fim - self.__data_inicio).days
        if dias <= 0:
            dias = 1
        return float(self.estrategia.calcular_diarias(self.veiculo, dias))

    def num_diarias(self) -> int:
        fim = self.__data_fim if self.__data_fim else date.today()
        dias = (fim - self.__data_inicio).days
        return max(dias, 1)
