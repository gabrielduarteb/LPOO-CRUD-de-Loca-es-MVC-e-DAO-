import tkinter as tk
from tkinter import ttk, messagebox
from control.veiculo_controller import VeiculoController
from view.veiculo_view import VeiculoView


class VeiculoListView(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Veiculos Cadastrados")
        self.geometry("680x400")
        self.controller = VeiculoController()
        self._construir_tela()
        self.carregar_dados()

    def _construir_tela(self):
        tk.Label(self, text="Veiculos Cadastrados", font=("Arial", 14, "bold")).pack(pady=10)

        colunas = ("placa", "tipo", "categoria", "taxa")
        self._tree = ttk.Treeview(self, columns=colunas, show="headings", height=12)
        self._tree.heading("placa",     text="Placa")
        self._tree.heading("tipo",      text="Tipo")
        self._tree.heading("categoria", text="Categoria")
        self._tree.heading("taxa",      text="Taxa Diaria")
        self._tree.column("placa",     width=150, anchor="center")
        self._tree.column("tipo",      width=150, anchor="center")
        self._tree.column("categoria", width=150, anchor="center")
        self._tree.column("taxa",      width=150, anchor="center")
        self._tree.pack(padx=10, pady=5)

        frame_botoes = tk.Frame(self)
        frame_botoes.pack(pady=10)
        tk.Button(frame_botoes, text="Novo",            width=15, command=self._novo).grid(row=0, column=0, padx=5)
        tk.Button(frame_botoes, text="Ver Informacoes", width=15, command=self._ver_info).grid(row=0, column=1, padx=5)

    def carregar_dados(self):
        for item in self._tree.get_children():
            self._tree.delete(item)
        for v in self.controller.listar_veiculos():
            self._tree.insert("", "end", values=(
                v.placa,
                v.__class__.__name__,
                v.categoria.value,
                f"R$ {v.taxa_diaria:.2f}",
            ))

    def _novo(self):
        janela = VeiculoView(self)
        self.wait_window(janela)
        self.carregar_dados()

    def _ver_info(self):
        sel = self._tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione um veiculo.", parent=self)
            return
        valores = self._tree.item(sel[0])["values"]
        messagebox.showinfo("Informacoes", (
            f"Placa:     {valores[0]}\n"
            f"Tipo:      {valores[1]}\n"
            f"Categoria: {valores[2]}\n"
            f"Taxa:      {valores[3]}"
        ), parent=self)
