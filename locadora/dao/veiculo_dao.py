import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from model.veiculo import Veiculo, VeiculoFactory, Categoria
from dao.db_config import DatabaseConfig
from dao.generic_dao import GenericDAO


class VeiculoDAO(GenericDAO):
    def __init__(self):
        self.conexao = DatabaseConfig.get_connection()

    def salvar(self, objeto_veiculo: Veiculo):
        if not self.conexao:
            raise Exception("Sem conexao com o BD")
        cursor = None
        try:
            cursor = self.conexao.cursor()
            query = """INSERT INTO tb_veiculos
                (vei_placa, vei_categoria, vei_taxa_diaria, vei_estado_atual, vei_tipo)
                VALUES (%s, %s, %s, %s, %s)"""
            cursor.execute(query, (
                objeto_veiculo.placa,
                objeto_veiculo.categoria.value,
                objeto_veiculo.taxa_diaria,
                objeto_veiculo.estado_atual.__class__.__name__,
                objeto_veiculo.__class__.__name__,
            ))
            self.conexao.commit()
            return True, "Veiculo cadastrado com sucesso"
        except Exception as e:
            self.conexao.rollback()
            return False, f"Erro ao inserir veiculo {objeto_veiculo.placa}: {e}"
        finally:
            if cursor:
                cursor.close()

    def listar_todos(self):
        if not self.conexao:
            return []
        cursor = None
        try:
            cursor = self.conexao.cursor()
            query = """SELECT vei_tipo, vei_placa, vei_categoria, vei_taxa_diaria
                       FROM tb_veiculos"""
            cursor.execute(query)
            linhas = cursor.fetchall()
            veiculos = []
            for linha in linhas:
                obj = VeiculoFactory.criar_veiculo(linha[0], linha[1], linha[2], float(linha[3]))
                veiculos.append(obj)
            return veiculos
        except Exception as e:
            print(f"Erro ao buscar veiculos: {e}")
            return []
        finally:
            if cursor:
                cursor.close()

    def remover(self, id_objeto):
        pass

    def atualizar(self, objeto):
        pass

    def buscar_por_placa(self, placa: str):
        if not self.conexao:
            return None
        cursor = None
        try:
            cursor = self.conexao.cursor()
            query = """SELECT vei_tipo, vei_placa, vei_categoria, vei_taxa_diaria
                       FROM tb_veiculos WHERE vei_placa = %s"""
            cursor.execute(query, (placa,))
            linha = cursor.fetchone()
            if linha:
                return VeiculoFactory.criar_veiculo(linha[0], linha[1], linha[2], float(linha[3]))
            return None
        except Exception as e:
            print(f"Erro ao buscar veiculo {placa}: {e}")
            return None
        finally:
            if cursor:
                cursor.close()

    def listar_disponiveis(self, data_inicio, data_fim, categoria: str = None):
        if not self.conexao:
            return []
        cursor = None
        try:
            cursor = self.conexao.cursor()
            query = """
                SELECT vei_tipo, vei_placa, vei_categoria, vei_taxa_diaria
                FROM tb_veiculos
                WHERE vei_placa NOT IN (
                    SELECT loc_veiculo_placa FROM tb_locacoes
                    WHERE loc_status IN ('reservado', 'locado')
                      AND loc_data_inicio <= %s
                      AND loc_data_fim   >= %s
                )
            """
            params = [data_fim, data_inicio]
            if categoria:
                query += " AND vei_categoria = %s"
                params.append(categoria.upper())
            cursor.execute(query, params)
            linhas = cursor.fetchall()
            veiculos = []
            for linha in linhas:
                obj = VeiculoFactory.criar_veiculo(linha[0], linha[1], linha[2], float(linha[3]))
                veiculos.append(obj)
            return veiculos
        except Exception as e:
            print(f"Erro ao buscar veiculos disponiveis: {e}")
            return []
        finally:
            if cursor:
                cursor.close()
