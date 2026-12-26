import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

ARQUIVO = Path(__file__).with_name("tarefas.json")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Minhas tarefas")
        self.geometry("460x480")
        self.minsize(360, 320)

        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.configure("Treeview", rowheight=30, font=("Segoe UI", 11))

        topo = ttk.Frame(self, padding=10)
        topo.pack(fill="x")
        self.entrada = ttk.Entry(topo, font=("Segoe UI", 12))
        self.entrada.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entrada.bind("<Return>", self.adicionar)
        ttk.Button(topo, text="Adicionar", command=self.adicionar).pack(side="left")

        # Rodapé empacotado antes da lista para não sumir ao encolher a janela
        rodape = ttk.Frame(self, padding=10)
        rodape.pack(side="bottom", fill="x")
        self.contador = ttk.Label(rodape)
        self.contador.pack(side="left")
        ttk.Button(rodape, text="Excluir", command=self.excluir).pack(side="right")
        ttk.Button(rodape, text="Concluir / reabrir",
                   command=self.alternar).pack(side="right", padx=8)

        self.lista = ttk.Treeview(self, show="tree", selectmode="browse")
        self.lista.pack(fill="both", expand=True, padx=10)
        self.lista.tag_configure("feita", foreground="gray")
        self.lista.bind("<Double-1>", self.alternar)
        self.lista.bind("<Delete>", self.excluir)

        self.tarefas = self.carregar()
        self.atualizar()
        self.entrada.focus()

    def carregar(self):
        if not ARQUIVO.exists():
            return []
        try:
            return json.loads(ARQUIVO.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            messagebox.showerror(
                "Erro", f"Não consegui ler {ARQUIVO.name}. "
                        "Corrija ou renomeie o arquivo e abra de novo.")
            self.destroy()
            raise SystemExit

    def salvar(self):
        ARQUIVO.write_text(
            json.dumps(self.tarefas, ensure_ascii=False, indent=2),
            encoding="utf-8")

    def atualizar(self):
        self.lista.delete(*self.lista.get_children())
        for i, t in enumerate(self.tarefas):
            marca = "✔" if t["feita"] else "○"
            self.lista.insert("", "end", iid=str(i),
                              text=f"{marca}  {t['texto']}",
                              tags=("feita",) if t["feita"] else ())
        pendentes = sum(not t["feita"] for t in self.tarefas)
        self.contador.config(text=f"Pendentes: {pendentes}")

    def adicionar(self, evento=None):
        texto = self.entrada.get().strip()
        if texto:
            self.tarefas.append({"texto": texto, "feita": False})
            self.entrada.delete(0, "end")
            self.salvar()
            self.atualizar()

    def alternar(self, evento=None):
        for iid in self.lista.selection():
            tarefa = self.tarefas[int(iid)]
            tarefa["feita"] = not tarefa["feita"]
            self.salvar()
            self.atualizar()
            self.lista.selection_set(iid)

    def excluir(self, evento=None):
        for iid in self.lista.selection():
            if messagebox.askyesno("Excluir", "Excluir esta tarefa?"):
                del self.tarefas[int(iid)]
                self.salvar()
                self.atualizar()


if __name__ == "__main__":
    App().mainloop()