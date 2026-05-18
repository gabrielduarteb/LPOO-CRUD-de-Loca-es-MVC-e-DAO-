from datetime import date
from dao.locacao_dao import LocacaoDAO
from dao.veiculo_dao import VeiculoDAO
from model.locacao import Locacao, StatusLocacao
from model.ExcecoesPersonalizadas import DataInvalidaError


class LocacaoController:
    def __init__(self):
        self.locacao_dao = LocacaoDAO()
        self.veiculo_dao = VeiculoDAO()

    def listar_locacoes(self):
        try:
            return self.locacao_dao.listar_todos()
        except Exception as e:
            print(f"Erro ao listar locacoes: {e}")
            return []

    def salvar_reserva(self, placa: str, data_inicio: date, data_fim: date):
        if not placa:
            return False, "Selecione um veiculo."
        if not data_inicio or not data_fim:
            return False, "Informe as datas de inicio e fim."
        if data_inicio > data_fim:
            return False, "A data de inicio nao pode ser posterior a data de fim."
        try:
            veiculo = self.veiculo_dao.buscar_por_placa(placa)
            if not veiculo:
                return False, f"Veiculo {placa} nao encontrado."
            locacao = Locacao(
                veiculo=veiculo,
                data_inicio=data_inicio,
                data_fim=data_fim,
                status=StatusLocacao.RESERVADO,
            )
            return self.locacao_dao.salvar(locacao)
        except DataInvalidaError as e:
            return False, str(e)
        except Exception as e:
            return False, f"Erro ao salvar reserva: {e}"

    def salvar_admin(self, placa: str, data_inicio: date, data_fim: date, status_str: str):
        if not placa:
            return False, "Selecione um veiculo."
        if not data_inicio or not data_fim:
            return False, "Informe as datas."
        if data_inicio > data_fim:
            return False, "A data de inicio nao pode ser posterior a data de fim."
        try:
            veiculo = self.veiculo_dao.buscar_por_placa(placa)
            if not veiculo:
                return False, f"Veiculo {placa} nao encontrado."
            status = StatusLocacao(status_str)
            locacao = Locacao(
                veiculo=veiculo,
                data_inicio=data_inicio,
                data_fim=data_fim,
                status=status,
            )
            return self.locacao_dao.salvar(locacao)
        except ValueError:
            return False, f"Status invalido: {status_str}"
        except Exception as e:
            return False, f"Erro ao salvar locacao: {e}"

    def atualizar_admin(self, locacao_id: int, placa: str,
                        data_inicio: date, data_fim: date, status_str: str):
        if not placa:
            return False, "Selecione um veiculo."
        if data_inicio > data_fim:
            return False, "A data de inicio nao pode ser posterior a data de fim."
        try:
            veiculo = self.veiculo_dao.buscar_por_placa(placa)
            if not veiculo:
                return False, f"Veiculo {placa} nao encontrado."
            status = StatusLocacao(status_str)
            locacao = Locacao(
                veiculo=veiculo,
                data_inicio=data_inicio,
                data_fim=data_fim,
                status=status,
                locacao_id=locacao_id,
            )
            return self.locacao_dao.atualizar(locacao)
        except ValueError:
            return False, f"Status invalido: {status_str}"
        except Exception as e:
            return False, f"Erro ao atualizar locacao: {e}"

    def remover_locacao(self, locacao_id: int):
        try:
            return self.locacao_dao.remover(locacao_id)
        except Exception as e:
            return False, f"Erro ao remover locacao: {e}"

    def locar(self, locacao: Locacao):
        if locacao.status != StatusLocacao.RESERVADO:
            return False, "So e possivel locar uma reserva com status 'reservado'."
        try:
            hoje = date.today()
            # Se a data de início for anterior a hoje, atualiza para hoje
            if locacao.data_inicio < hoje:
                nova_data_inicio = hoje
                # Se a data de fim também for anterior a hoje, atualiza para hoje
                nova_data_fim = hoje if (locacao.data_fim and locacao.data_fim < hoje) else locacao.data_fim
            else:
                nova_data_inicio = locacao.data_inicio
                nova_data_fim = locacao.data_fim

            return self.locacao_dao.atualizar_status(
                locacao.locacao_id,
                StatusLocacao.LOCADO,
                data_inicio=nova_data_inicio,
                data_fim=nova_data_fim,
            )
        except Exception as e:
            return False, f"Erro ao locar veiculo: {e}"

    def devolver(self, locacao: Locacao):
        if locacao.status != StatusLocacao.LOCADO:
            return False, "So e possivel devolver uma locacao com status 'locado'."
        hoje = date.today()
        if locacao.data_inicio > hoje:
            return False, "A data de devolucao deve ser posterior a data de inicio."
        try:
            sucesso, msg = self.locacao_dao.atualizar_status(
                locacao.locacao_id,
                StatusLocacao.DEVOLVIDO,
                data_fim=hoje,
            )
            if sucesso:
                locacao.data_fim = hoje
                locacao.status   = StatusLocacao.DEVOLVIDO
                dias  = locacao.num_diarias()
                valor = locacao.calcular_valor_locacao()
                return True, {
                    "data_inicio": locacao.data_inicio,
                    "data_fim":    hoje,
                    "dias":        dias,
                    "valor":       valor,
                }
            return False, msg
        except Exception as e:
            return False, f"Erro ao devolver veiculo: {e}"

    def cancelar(self, locacao: Locacao):
        if locacao.status != StatusLocacao.RESERVADO:
            return False, "So e possivel cancelar uma locacao com status 'reservado'."
        try:
            return self.locacao_dao.atualizar_status(
                locacao.locacao_id,
                StatusLocacao.CANCELADO,
            )
        except Exception as e:
            return False, f"Erro ao cancelar locacao: {e}"

    def detalhes(self, locacao: Locacao) -> str:
        v = locacao.veiculo
        cabecalho = (
            f"ID:       {locacao.locacao_id}\n"
            f"Veiculo:  {v.placa} ({v.__class__.__name__} - {v.categoria.value})\n"
            f"Status:   {locacao.status.value.upper()}\n"
        )
        if locacao.status == StatusLocacao.CANCELADO:
            return cabecalho + "Locacao cancelada. Nenhum valor cobrado."
        if locacao.status == StatusLocacao.DEVOLVIDO:
            dias  = locacao.num_diarias()
            valor = locacao.calcular_valor_locacao()
            return (
                cabecalho +
                f"Inicio:    {locacao.data_inicio}\n"
                f"Devolucao: {locacao.data_fim}\n"
                f"Diarias:   {dias}\n"
                f"Valor:     R$ {valor:.2f}"
            )
        valor_est = locacao.calcular_valor_locacao()
        return (
            cabecalho +
            f"Inicio:    {locacao.data_inicio}\n"
            f"Prev. fim: {locacao.data_fim}\n"
            f"Val. est:  R$ {valor_est:.2f}"
        )