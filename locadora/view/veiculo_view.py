import tkinter as tk
from tkinter import ttk, messagebox
from control.veiculo_controller import VeiculoController


class VeiculoView(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Cadastrar Novo Veiculo")
        self.resizable(False, False)
        self.grab_set()
        self.controller = VeiculoController()
        self._construir_tela()

    def _construir_tela(self):
        tk.Label(self, text="Cadastrar Veiculo", font=("Arial", 13, "bold")).grid(
            row=0, column=0, columnspan=2, pady=10
        )
        tk.Label(self, text="Placa:").grid(row=1, column=0, sticky="e", padx=10, pady=5)
        self._entry_placa = tk.Entry(self, width=25)
        self._entry_placa.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(self, text="Tipo:").grid(row=2, column=0, sticky="e", padx=10, pady=5)
        self._var_tipo = tk.StringVar(value="Carro")
        frame_tipo = tk.Frame(self)
        frame_tipo.grid(row=2, column=1, sticky="w", padx=10)
        tk.Radiobutton(frame_tipo, text="Carro",     variable=self._var_tipo, value="Carro").pack(side="left")
        tk.Radiobutton(frame_tipo, text="Motorhome", variable=self._var_tipo, value="Motorhome").pack(side="left")

        tk.Label(self, text="Categoria:").grid(row=3, column=0, sticky="e", padx=10, pady=5)
        self._var_categoria = tk.StringVar(value="ECONOMICO")
        ttk.Combobox(
            self, textvariable=self._var_categoria,
            values=["ECONOMICO", "EXECUTIVO"],
            state="readonly", width=22,
        ).grid(row=3, column=1, padx=10, pady=5, sticky="w")

        tk.Label(self, text="Taxa Diaria (R$):").grid(row=4, column=0, sticky="e", padx=10, pady=5)
        self._entry_taxa = tk.Entry(self, width=25)
        self._entry_taxa.grid(row=4, column=1, padx=10, pady=5)

        tk.Button(self, text="Salvar", width=15, command=self._salvar).grid(
            row=5, column=0, columnspan=2, pady=15
        )

    def _salvar(self):
        sucesso, msg = self.controller.salvar_veiculo(
            self._entry_placa.get().strip(),
            self._var_tipo.get(),
            self._var_categoria.get(),
            self._entry_taxa.get().strip(),
        )
        if sucesso:
            messagebox.showinfo("Sucesso", msg, parent=self)
            self.destroy()
        else:
            messagebox.showerror("Erro", msg, parent=self)
