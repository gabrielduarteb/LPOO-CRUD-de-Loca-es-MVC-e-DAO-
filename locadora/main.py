import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import tkinter as tk
from view.veiculo_list_view import VeiculoListView
from view.janela_listagem_locacoes import JanelaListagemLocacoes
from view.janela_locacao_usuario import JanelaLocacaoUsuario


class JanelaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Locadora de Veiculos")
        self.geometry("500x300")
        self.resizable(False, False)
        self._construir_menu()
        self._construir_tela()

    def _construir_menu(self):
        menubar = tk.Menu(self)

        menu_cadastro = tk.Menu(menubar, tearoff=0)
        menu_cadastro.add_command(label="Veiculos",          command=self._abrir_veiculos)
        menu_cadastro.add_command(label="Locacoes (Admin)",  command=self._abrir_locacoes_admin)
        menubar.add_cascade(label="Cadastro", menu=menu_cadastro)

        menu_acao = tk.Menu(menubar, tearoff=0)
        menu_acao.add_command(label="Locar Veiculo", command=self._abrir_locacao_usuario)
        menubar.add_cascade(label="Acao", menu=menu_acao)

        self.config(menu=menubar)

    def _construir_tela(self):
        tk.Label(self, text="Locadora de Veiculos", font=("Arial", 18, "bold")).pack(expand=True)
        tk.Label(self, text="Use o menu acima para navegar pelo sistema.", font=("Arial", 10), fg="gray").pack()

    def _abrir_veiculos(self):
        VeiculoListView(self)

    def _abrir_locacoes_admin(self):
        JanelaListagemLocacoes(self)

    def _abrir_locacao_usuario(self):
        JanelaLocacaoUsuario(self)


if __name__ == "__main__":
    app = JanelaPrincipal()
    app.mainloop()
