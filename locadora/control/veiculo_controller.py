from dao.veiculo_dao import VeiculoDAO
from model.veiculo import Categoria, VeiculoFactory


class VeiculoController:
    def __init__(self):
        self.veiculo_dao = VeiculoDAO()

    def salvar_veiculo(self, placa: str, tipo_str: str, categoria_str: str, taxa_str: str):
        if not placa or not tipo_str or not categoria_str or not taxa_str:
            return False, "Preencha todos os campos"
        try:
            taxa_num = float(taxa_str.replace(',', '.'))
            if taxa_num <= 0:
                return False, "A taxa diaria deve ser um valor positivo"
            veiculo_existente = self.veiculo_dao.buscar_por_placa(placa)
            if veiculo_existente:
                return False, f"Veiculo com placa {placa} ja esta cadastrado"
            categoria_enum = Categoria[categoria_str.upper()]
            novo_veiculo = VeiculoFactory.criar_veiculo(
                tipo_str.strip().lower(), placa.upper(), categoria_enum, taxa_num
            )
            return self.veiculo_dao.salvar(novo_veiculo)
        except KeyError:
            return False, "Categoria invalida. Use ECONOMICO ou EXECUTIVO"
        except ValueError as e:
            return False, f"Valor numerico invalido: {e}"
        except Exception as e:
            return False, f"Erro inesperado: {e}"

    def listar_veiculos(self):
        try:
            return self.veiculo_dao.listar_todos()
        except Exception as e:
            print(f"Erro ao listar veiculos: {e}")
            return []

    def buscar_por_placa(self, placa: str):
        try:
            return self.veiculo_dao.buscar_por_placa(placa.strip().upper())
        except Exception as e:
            print(f"Erro ao buscar veiculo: {e}")
            return None

    def listar_disponiveis(self, data_inicio, data_fim, categoria: str = None):
        try:
            return self.veiculo_dao.listar_disponiveis(data_inicio, data_fim, categoria)
        except Exception as e:
            print(f"Erro ao listar veiculos disponiveis: {e}")
            return []
