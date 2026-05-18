import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from control.locacao_controller import LocacaoController
from control.veiculo_controller import VeiculoController


class JanelaNovaReserva(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Nova Reserva")
        self.resizable(False, False)
        self.grab_set()
        self.loc_controller = LocacaoController()
        self.vei_controller = VeiculoController()
        self._veiculos_disponiveis = []
        self._construir_tela()

    def _construir_tela(self):
        tk.Label(self, text="Nova Reserva", font=("Arial", 13, "bold")).grid(
            row=0, column=0, columnspan=2, pady=10
        )

        tk.Label(self, text="Data Inicio (AAAA-MM-DD):").grid(row=1, column=0, sticky="e", padx=10, pady=5)
        self._entry_inicio = tk.Entry(self, width=20)
        self._entry_inicio.insert(0, str(date.today()))
        self._entry_inicio.grid(row=1, column=1, padx=10, pady=5, sticky="w")

        tk.Label(self, text="Data Fim (AAAA-MM-DD):").grid(row=2, column=0, sticky="e", padx=10, pady=5)
        self._entry_fim = tk.Entry(self, width=20)
        self._entry_fim.grid(row=2, column=1, padx=10, pady=5, sticky="w")

        tk.Label(self, text="Categoria:").grid(row=3, column=0, sticky="e", padx=10, pady=5)
        self._var_categoria = tk.StringVar(value="Todas")
        ttk.Combobox(
            self, textvariable=self._var_categoria,
            values=["Todas", "ECONOMICO", "EXECUTIVO"],
            state="readonly", width=17,
        ).grid(row=3, column=1, padx=10, pady=5, sticky="w")

        tk.Button(self, text="Buscar Veiculos Disponiveis", command=self._buscar_veiculos).grid(
            row=4, column=0, columnspan=2, pady=8
        )

        tk.Label(self, text="Veiculos Disponiveis:").grid(row=5, column=0, sticky="nw", padx=10)
        self._listbox = tk.Listbox(self, width=50, height=6)
        self._listbox.grid(row=5, column=1, padx=10, pady=5, sticky="w")

        tk.Button(self, text="Confirmar Reserva", width=20, command=self._salvar).grid(
            row=6, column=0, columnspan=2, pady=15
        )

    def _buscar_veiculos(self):
        try:
            data_inicio = date.fromisoformat(self._entry_inicio.get().strip())
            data_fim    = date.fromisoformat(self._entry_fim.get().strip())
        except ValueError:
            messagebox.showerror("Data invalida", "Use o formato AAAA-MM-DD.", parent=self)
            return

        if data_inicio > data_fim:
            messagebox.showerror("Data invalida", "A data de inicio nao pode ser posterior a data de fim.", parent=self)
            return

        cat = self._var_categoria.get()
        categoria = None if cat == "Todas" else cat

        self._veiculos_disponiveis = self.vei_controller.listar_disponiveis(data_inicio, data_fim, categoria)
        self._listbox.delete(0, tk.END)

        if not self._veiculos_disponiveis:
            self._listbox.insert(tk.END, "Nenhum veiculo disponivel para o periodo.")
            return

        for v in self._veiculos_disponiveis:
            self._listbox.insert(
                tk.END,
                f"{v.placa}  |  {v.__class__.__name__}  |  {v.categoria.value}  |  R$ {v.taxa_diaria:.2f}/dia"
            )

    def _salvar(self):
        sel = self._listbox.curselection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione um veiculo disponivel.", parent=self)
            return
        if not self._veiculos_disponiveis:
            return

        veiculo = self._veiculos_disponiveis[sel[0]]

        try:
            data_inicio = date.fromisoformat(self._entry_inicio.get().strip())
            data_fim    = date.fromisoformat(self._entry_fim.get().strip())
        except ValueError:
            messagebox.showerror("Data invalida", "Use o formato AAAA-MM-DD.", parent=self)
            return

        sucesso, msg = self.loc_controller.salvar_reserva(veiculo.placa, data_inicio, data_fim)
        if sucesso:
            messagebox.showinfo("Sucesso", msg, parent=self)
            self.destroy()
        else:
            messagebox.showerror("Erro", msg, parent=self)
