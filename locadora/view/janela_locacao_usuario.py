import tkinter as tk
from tkinter import ttk, messagebox
from model.locacao import StatusLocacao
from control.locacao_controller import LocacaoController
from view.janela_nova_reserva import JanelaNovaReserva


class JanelaLocacaoUsuario(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Locar Veiculo - Usuario")
        self.geometry("800x430")
        self.controller = LocacaoController()
        self._construir_tela()
        self.carregar_dados()

    def _construir_tela(self):
        tk.Label(self, text="Locacoes", font=("Arial", 14, "bold")).pack(pady=8)

        colunas = ("id", "placa", "tipo", "inicio", "fim", "status")
        self._tree = ttk.Treeview(self, columns=colunas, show="headings", height=12)
        cabecalhos = {
            "id":     ("ID", 50),
            "placa":  ("Placa", 110),
            "tipo":   ("Tipo", 110),
            "inicio": ("Inicio", 110),
            "fim":    ("Fim Previsto", 120),
            "status": ("Status", 110),
        }
        for col, (titulo, larg) in cabecalhos.items():
            self._tree.heading(col, text=titulo)
            self._tree.column(col, width=larg, anchor="center")
        self._tree.pack(padx=10, pady=5)
        self._tree.bind("<<TreeviewSelect>>", self._ao_selecionar)

        frame_botoes = tk.Frame(self)
        frame_botoes.pack(pady=10)

        tk.Button(frame_botoes, text="Nova Reserva", width=14, command=self._nova_reserva).grid(row=0, column=0, padx=4)
        tk.Button(frame_botoes, text="Ver Detalhes", width=14, command=self._ver_detalhes).grid(row=0, column=1, padx=4)

        self._btn_locar    = tk.Button(frame_botoes, text="Locar",    width=14, command=self._locar,    state="disabled")
        self._btn_devolver = tk.Button(frame_botoes, text="Devolver", width=14, command=self._devolver, state="disabled")
        self._btn_cancelar = tk.Button(frame_botoes, text="Cancelar", width=14, command=self._cancelar, state="disabled")
        self._btn_locar.grid(row=0, column=2, padx=4)
        self._btn_devolver.grid(row=0, column=3, padx=4)
        self._btn_cancelar.grid(row=0, column=4, padx=4)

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

    def _ao_selecionar(self, event=None):
        loc = self._locacao_selecionada()
        if loc is None:
            return
        self._btn_locar.config(   state="normal" if loc.status == StatusLocacao.RESERVADO else "disabled")
        self._btn_devolver.config(state="normal" if loc.status == StatusLocacao.LOCADO    else "disabled")
        self._btn_cancelar.config(state="normal" if loc.status == StatusLocacao.RESERVADO else "disabled")

    def _locacao_selecionada(self):
        sel = self._tree.selection()
        if not sel:
            return None
        return self._locacoes[self._tree.index(sel[0])]

    def _nova_reserva(self):
        janela = JanelaNovaReserva(self)
        self.wait_window(janela)
        self.carregar_dados()

    def _ver_detalhes(self):
        loc = self._locacao_selecionada()
        if not loc:
            messagebox.showwarning("Aviso", "Selecione uma locacao.", parent=self)
            return
        messagebox.showinfo("Detalhes", self.controller.detalhes(loc), parent=self)

    def _locar(self):
        loc = self._locacao_selecionada()
        if not loc:
            return
        sucesso, msg = self.controller.locar(loc)
        if sucesso:
            messagebox.showinfo("Sucesso", msg, parent=self)
            self.carregar_dados()
        else:
            messagebox.showerror("Erro", msg, parent=self)

    def _devolver(self):
        loc = self._locacao_selecionada()
        if not loc:
            return
        sucesso, resultado = self.controller.devolver(loc)
        if sucesso:
            r = resultado
            messagebox.showinfo("Devolucao Registrada", (
                f"Data de inicio:    {r['data_inicio']}\n"
                f"Data de devolucao: {r['data_fim']}\n"
                f"Numero de diarias: {r['dias']}\n"
                f"Valor total:       R$ {r['valor']:.2f}"
            ), parent=self)
            self.carregar_dados()
        else:
            messagebox.showerror("Erro", resultado, parent=self)

    def _cancelar(self):
        loc = self._locacao_selecionada()
        if not loc:
            return
        if not messagebox.askyesno("Confirmar", f"Cancelar a locacao #{loc.locacao_id}?", parent=self):
            return
        sucesso, msg = self.controller.cancelar(loc)
        if sucesso:
            messagebox.showinfo("Sucesso", msg, parent=self)
            self.carregar_dados()
        else:
            messagebox.showerror("Erro", msg, parent=self)
