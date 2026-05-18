import tkinter as tk
from tkinter import ttk, messagebox
from control.locacao_controller import LocacaoController
from view.janela_cadastro_locacao import JanelaCadastroLocacao


class JanelaListagemLocacoes(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Locacoes - Administrador")
        self.geometry("820x450")
        self.controller = LocacaoController()
        self._construir_tela()
        self.carregar_dados()

    def _construir_tela(self):
        tk.Label(self, text="Gerenciar Locacoes (Admin)", font=("Arial", 14, "bold")).pack(pady=8)

        colunas = ("id", "placa", "tipo", "inicio", "fim", "status")
        self._tree = ttk.Treeview(self, columns=colunas, show="headings", height=13)
        cabecalhos = {
            "id":     ("ID", 50),
            "placa":  ("Placa", 110),
            "tipo":   ("Tipo", 110),
            "inicio": ("Inicio", 110),
            "fim":    ("Fim", 110),
            "status": ("Status", 120),
        }
        for col, (titulo, larg) in cabecalhos.items():
            self._tree.heading(col, text=titulo)
            self._tree.column(col, width=larg, anchor="center")
        self._tree.pack(padx=10, pady=5)

        frame_botoes = tk.Frame(self)
        frame_botoes.pack(pady=10)
        tk.Button(frame_botoes, text="Novo",         width=14, command=self._novo).grid(row=0, column=0, padx=5)
        tk.Button(frame_botoes, text="Editar",       width=14, command=self._editar).grid(row=0, column=1, padx=5)
        tk.Button(frame_botoes, text="Remover",      width=14, command=self._remover).grid(row=0, column=2, padx=5)
        tk.Button(frame_botoes, text="Ver Detalhes", width=14, command=self._ver_detalhes).grid(row=0, column=3, padx=5)

    def carregar_dados(self):
        for item in self._tree.get_children():
            self._tree.delete(item)
        self._locacoes = self.controller.listar_locacoes()
        for loc in self._locacoes:
            self._tree.insert("", "end", values=(
                loc.locacao_id,
                loc.veiculo.placa,
                loc.veiculo.__class__.__name__,
                loc.data_inicio,
                loc.data_fim if loc.data_fim else "-",
                loc.status.value,
            ))

    def _locacao_selecionada(self):
        sel = self._tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione uma locacao.", parent=self)
            return None
        return self._locacoes[self._tree.index(sel[0])]

    def _novo(self):
        janela = JanelaCadastroLocacao(self)
        self.wait_window(janela)
        self.carregar_dados()

    def _editar(self):
        loc = self._locacao_selecionada()
        if not loc:
            return
        janela = JanelaCadastroLocacao(self, locacao_obj=loc)
        self.wait_window(janela)
        self.carregar_dados()

    def _remover(self):
        loc = self._locacao_selecionada()
        if not loc:
            return
        if not messagebox.askyesno("Confirmar", f"Remover a locacao #{loc.locacao_id}?", parent=self):
            return
        sucesso, msg = self.controller.remover_locacao(loc.locacao_id)
        if sucesso:
            messagebox.showinfo("Sucesso", msg, parent=self)
            self.carregar_dados()
        else:
            messagebox.showerror("Erro", msg, parent=self)

    def _ver_detalhes(self):
        loc = self._locacao_selecionada()
        if not loc:
            return
        messagebox.showinfo("Detalhes", self.controller.detalhes(loc), parent=self)
