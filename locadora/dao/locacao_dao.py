import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from datetime import date
from model.locacao import Locacao, StatusLocacao
from model.veiculo import VeiculoFactory
from dao.db_config import DatabaseConfig
from dao.generic_dao import GenericDAO


class LocacaoDAO(GenericDAO):
    def __init__(self):
        self.conexao = DatabaseConfig.get_connection()

    def salvar(self, locacao: Locacao):
        if not self.conexao:
            raise Exception("Sem conexao com o BD")
        cursor = None
        try:
            cursor = self.conexao.cursor()
            query = """
                INSERT INTO tb_locacoes
                    (loc_veiculo_placa, loc_data_inicio, loc_data_fim, loc_status)
                VALUES (%s, %s, %s, %s)
                RETURNING loc_id
            """
            cursor.execute(query, (
                locacao.veiculo.placa,
                locacao.data_inicio,
                locacao.data_fim,
                locacao.status.value,
            ))
            locacao.locacao_id = cursor.fetchone()[0]
            self.conexao.commit()
            return True, "Locacao cadastrada com sucesso"
        except Exception as e:
            self.conexao.rollback()
            return False, f"Erro ao salvar locacao: {e}"
        finally:
            if cursor:
                cursor.close()

    def listar_todos(self):
        if not self.conexao:
            return []
        cursor = None
        try:
            cursor = self.conexao.cursor()
            query = """
                SELECT l.loc_id, l.loc_data_inicio, l.loc_data_fim, l.loc_status,
                       v.vei_tipo, v.vei_placa, v.vei_categoria, v.vei_taxa_diaria
                FROM tb_locacoes l
                JOIN tb_veiculos v ON v.vei_placa = l.loc_veiculo_placa
                ORDER BY l.loc_id DESC
            """
            cursor.execute(query)
            return self._montar_lista(cursor.fetchall())
        except Exception as e:
            print(f"Erro ao listar locacoes: {e}")
            return []
        finally:
            if cursor:
                cursor.close()

    def remover(self, id_objeto: int):
        if not self.conexao:
            raise Exception("Sem conexao com o BD")
        cursor = None
        try:
            cursor = self.conexao.cursor()
            cursor.execute("DELETE FROM tb_locacoes WHERE loc_id = %s", (id_objeto,))
            self.conexao.commit()
            return True, "Locacao removida com sucesso"
        except Exception as e:
            self.conexao.rollback()
            return False, f"Erro ao remover locacao: {e}"
        finally:
            if cursor:
                cursor.close()

    def atualizar(self, locacao: Locacao):
        if not self.conexao:
            raise Exception("Sem conexao com o BD")
        cursor = None
        try:
            cursor = self.conexao.cursor()
            query = """
                UPDATE tb_locacoes SET
                    loc_veiculo_placa = %s,
                    loc_data_inicio   = %s,
                    loc_data_fim      = %s,
                    loc_status        = %s
                WHERE loc_id = %s
            """
            cursor.execute(query, (
                locacao.veiculo.placa,
                locacao.data_inicio,
                locacao.data_fim,
                locacao.status.value,
                locacao.locacao_id,
            ))
            self.conexao.commit()
            return True, "Locacao atualizada com sucesso"
        except Exception as e:
            self.conexao.rollback()
            return False, f"Erro ao atualizar locacao: {e}"
        finally:
            if cursor:
                cursor.close()

    def atualizar_status(self, locacao_id: int, novo_status: StatusLocacao,
                     data_inicio: date = None, data_fim: date = None):
        if not self.conexao:
            raise Exception("Sem conexao com o BD")
        cursor = None
        try:
            cursor = self.conexao.cursor()

            sets = ["loc_status = %s"]
            params = [novo_status.value]

            if data_inicio is not None:
                sets.append("loc_data_inicio = %s")
                params.append(data_inicio)

            if data_fim is not None:
                sets.append("loc_data_fim = %s")
                params.append(data_fim)

            params.append(locacao_id)
            query = f"UPDATE tb_locacoes SET {', '.join(sets)} WHERE loc_id = %s"

            cursor.execute(query, params)
            self.conexao.commit()
            return True, "Status atualizado com sucesso"
        except Exception as e:
            self.conexao.rollback()
            return False, f"Erro ao atualizar status: {e}"
        finally:
            if cursor:
                cursor.close()

    def _montar_lista(self, linhas: list) -> list:
        locacoes = []
        for linha in linhas:
            loc_id, data_ini, data_fim, status_str, \
            vei_tipo, vei_placa, vei_cat, vei_taxa = linha
            veiculo = VeiculoFactory.criar_veiculo(vei_tipo, vei_placa, vei_cat, float(vei_taxa))
            status  = StatusLocacao(status_str)
            locacao = Locacao(
                veiculo=veiculo,
                data_inicio=data_ini,
                data_fim=data_fim,
                status=status,
                locacao_id=loc_id,
            )
            locacoes.append(locacao)
        return locacoes