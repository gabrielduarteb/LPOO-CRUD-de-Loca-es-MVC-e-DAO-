import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from model.locacao import StatusLocacao
from control.locacao_controller import LocacaoController


class JanelaCadastroLocacao(tk.Toplevel):
    STATUS_OPCOES = [s.value for s in StatusLocacao]

    def __init__(self, parent, locacao_obj=None):
        super().__init__(parent)
        self.resizable(False, False)
        self.grab_set()
        self.loc_controller = LocacaoController()
        self._locacao_obj   = locacao_obj
        self._modo_edicao   = locacao_obj is not None
        self.title("Editar Locacao" if self._modo_edicao else "Nova Locacao (Admin)")
        self._construir_tela()
        if self._modo_edicao:
            self._preencher_campos()

    def _construir_tela(self):
        titulo = "Editar Locacao" if self._modo_edicao else "Nova Locacao (Admin)"
        tk.Label(self, text=titulo, font=("Arial", 13, "bold")).grid(
            row=0, column=0, columnspan=2, pady=10
        )

        tk.Label(self, text="Placa do Veiculo:").grid(row=1, column=0, sticky="e", padx=10, pady=5)
        self._entry_placa = tk.Entry(self, width=20)
        self._entry_placa.grid(row=1, column=1, padx=10, pady=5, sticky="w")

        tk.Label(self, text="Data Inicio (AAAA-MM-DD):").grid(row=2, column=0, sticky="e", padx=10, pady=5)
        self._entry_inicio = tk.Entry(self, width=20)
        self._entry_inicio.insert(0, str(date.today()))
        self._entry_inicio.grid(row=2, column=1, padx=10, pady=5, sticky="w")

        tk.Label(self, text="Data Fim (AAAA-MM-DD):").grid(row=3, column=0, sticky="e", padx=10, pady=5)
        self._entry_fim = tk.Entry(self, width=20)
        self._entry_fim.grid(row=3, column=1, padx=10, pady=5, sticky="w")

        tk.Label(self, text="Status:").grid(row=4, column=0, sticky="e", padx=10, pady=5)
        self._var_status = tk.StringVar(value=StatusLocacao.RESERVADO.value)
        ttk.Combobox(
            self, textvariable=self._var_status,
            values=self.STATUS_OPCOES,
            state="readonly", width=17,
        ).grid(row=4, column=1, padx=10, pady=5, sticky="w")

        tk.Button(self, text="Salvar", width=15, command=self._salvar).grid(
            row=5, column=0, columnspan=2, pady=15
        )

    def _preencher_campos(self):
        loc = self._locacao_obj
        self._entry_placa.insert(0, loc.veiculo.placa)
        self._entry_inicio.delete(0, tk.END)
        self._entry_inicio.insert(0, str(loc.data_inicio))
        self._entry_fim.delete(0, tk.END)
        self._entry_fim.insert(0, str(loc.data_fim) if loc.data_fim else "")
        self._var_status.set(loc.status.value)

    def _salvar(self):
        placa      = self._entry_placa.get().strip().upper()
        inicio_str = self._entry_inicio.get().strip()
        fim_str    = self._entry_fim.get().strip()
        status_str = self._var_status.get()

        try:
            data_inicio = date.fromisoformat(inicio_str)
            data_fim    = date.fromisoformat(fim_str)
        except ValueError:
            messagebox.showerror("Data invalida", "Use o formato AAAA-MM-DD.", parent=self)
            return

        if self._modo_edicao:
            sucesso, msg = self.loc_controller.atualizar_admin(
                self._locacao_obj.locacao_id, placa, data_inicio, data_fim, status_str
            )
        else:
            sucesso, msg = self.loc_controller.salvar_admin(
                placa, data_inicio, data_fim, status_str
            )

        if sucesso:
            messagebox.showinfo("Sucesso", msg, parent=self)
            self.destroy()
        else:
            messagebox.showerror("Erro", msg, parent=self)
