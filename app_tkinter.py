"""Aplicação desktop (Tkinter) para administração completa (CRUD) dos dados
das tabelas clientes, destinos e vendas no Supabase (PostgreSQL).
"""

import tkinter as tk
from tkinter import messagebox, ttk

from db import supabase_client


class CrudTab(ttk.Frame):
    """Uma aba genérica de CRUD sobre uma tabela do Supabase.

    `campos` é uma lista de dicts: {"key", "label", "kind": "texto"|"select"}
    Para campos "select", `opcoes_fn` deve retornar uma lista de (rótulo, valor)
    usada para preencher um combobox (chaves estrangeiras).
    """

    def __init__(self, parent, campos, listar_fn, criar_fn, atualizar_fn, excluir_fn):
        super().__init__(parent)
        self.campos = campos
        self.listar_fn = listar_fn
        self.criar_fn = criar_fn
        self.atualizar_fn = atualizar_fn
        self.excluir_fn = excluir_fn
        self.selecionado_id = None
        self._opcoes_cache = {}

        form = ttk.Frame(self)
        form.pack(fill="x", padx=10, pady=10)

        self.vars = {}
        self.widgets = {}
        for i, campo in enumerate(campos):
            ttk.Label(form, text=campo["label"]).grid(row=i, column=0, sticky="w", pady=2)
            if campo["kind"] == "select":
                var = tk.StringVar()
                widget = ttk.Combobox(form, textvariable=var, state="readonly", width=40)
                widget.grid(row=i, column=1, sticky="w", padx=5)
            else:
                var = tk.StringVar()
                widget = ttk.Entry(form, textvariable=var, width=42)
                widget.grid(row=i, column=1, sticky="w", padx=5)
            self.vars[campo["key"]] = var
            self.widgets[campo["key"]] = widget

        botoes = ttk.Frame(self)
        botoes.pack(fill="x", padx=10)
        ttk.Button(botoes, text="Cadastrar", command=self.cadastrar).pack(side="left", padx=2)
        ttk.Button(botoes, text="Atualizar", command=self.atualizar).pack(side="left", padx=2)
        ttk.Button(botoes, text="Excluir", command=self.excluir).pack(side="left", padx=2)
        ttk.Button(botoes, text="Limpar campos", command=self.limpar).pack(side="left", padx=2)
        ttk.Button(botoes, text="Atualizar Lista", command=self.atualizar_lista).pack(side="left", padx=2)

        colunas = ["id"] + [c["key"] for c in campos]
        self.tree = ttk.Treeview(self, columns=colunas, show="headings", height=12)
        for col in colunas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=140)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree.bind("<<TreeviewSelect>>", self.ao_selecionar)

        self.status = ttk.Label(self, text="")
        self.status.pack(fill="x", padx=10, pady=(0, 10))

        self.atualizar_opcoes_select()
        self.atualizar_lista()

    def atualizar_opcoes_select(self):
        for campo in self.campos:
            if campo["kind"] == "select":
                try:
                    opcoes = campo["opcoes_fn"]()
                except Exception as e:
                    self.status.config(text=f"Erro ao consultar: {e}")
                    opcoes = []
                self._opcoes_cache[campo["key"]] = opcoes
                self.widgets[campo["key"]]["values"] = [rotulo for rotulo, _ in opcoes]

    def _valor_de(self, campo):
        texto = self.vars[campo["key"]].get()
        if campo["kind"] == "select":
            for rotulo, valor in self._opcoes_cache.get(campo["key"], []):
                if rotulo == texto:
                    return valor
            return None
        return texto

    def _definir_select(self, key, valor):
        for rotulo, val in self._opcoes_cache.get(key, []):
            if val == valor:
                self.vars[key].set(rotulo)
                return
        self.vars[key].set("")

    def coletar_dados(self):
        dados = {}
        for campo in self.campos:
            valor = self._valor_de(campo)
            if not valor:
                messagebox.showwarning("Campos obrigatórios", f'Preencha o campo "{campo["label"]}".')
                return None
            dados[campo["key"]] = valor
        return dados

    def limpar(self):
        for var in self.vars.values():
            var.set("")
        self.selecionado_id = None
        self.tree.selection_remove(self.tree.selection())

    def atualizar_lista(self):
        self.atualizar_opcoes_select()
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            registros = self.listar_fn()
        except Exception as e:
            self.status.config(text=f"Erro ao consultar: {e}")
            return
        for reg in registros:
            valores = [reg["id"]] + [reg.get(c["key"], "") for c in self.campos]
            self.tree.insert("", "end", iid=reg["id"], values=valores)
        self.status.config(text=f"{len(registros)} registro(s) carregado(s).")

    def ao_selecionar(self, _event):
        selecao = self.tree.selection()
        if not selecao:
            return
        item = self.tree.item(selecao[0])
        valores = item["values"]
        self.selecionado_id = valores[0]
        for campo, valor in zip(self.campos, valores[1:]):
            if campo["kind"] == "select":
                self._definir_select(campo["key"], valor)
            else:
                self.vars[campo["key"]].set(valor)

    def cadastrar(self):
        dados = self.coletar_dados()
        if dados is None:
            return
        try:
            self.criar_fn(**dados)
            self.status.config(text="Registro cadastrado com sucesso.")
            self.limpar()
            self.atualizar_lista()
        except Exception as e:
            messagebox.showerror("Erro ao cadastrar", str(e))

    def atualizar(self):
        if self.selecionado_id is None:
            messagebox.showwarning("Nenhum registro selecionado", "Selecione um registro na lista para atualizar.")
            return
        dados = self.coletar_dados()
        if dados is None:
            return
        try:
            self.atualizar_fn(id_=self.selecionado_id, **dados)
            self.status.config(text="Registro atualizado com sucesso.")
            self.limpar()
            self.atualizar_lista()
        except Exception as e:
            messagebox.showerror("Erro ao atualizar", str(e))

    def excluir(self):
        if self.selecionado_id is None:
            messagebox.showwarning("Nenhum registro selecionado", "Selecione um registro na lista para excluir.")
            return
        if not messagebox.askyesno("Confirmar exclusão", f"Excluir o registro id {self.selecionado_id}?"):
            return
        try:
            self.excluir_fn(self.selecionado_id)
            self.status.config(text="Registro excluído com sucesso.")
            self.limpar()
            self.atualizar_lista()
        except Exception as e:
            messagebox.showerror("Erro ao excluir", str(e))


def main():
    root = tk.Tk()
    root.title("Agência de Viagens - Administração (Supabase)")
    root.geometry("820x560")

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)

    aba_clientes = CrudTab(
        notebook,
        campos=[
            {"key": "nome", "label": "Nome", "kind": "texto"},
            {"key": "email", "label": "Email", "kind": "texto"},
        ],
        listar_fn=supabase_client.listar_clientes,
        criar_fn=supabase_client.criar_cliente,
        atualizar_fn=supabase_client.atualizar_cliente,
        excluir_fn=supabase_client.excluir_cliente,
    )
    notebook.add(aba_clientes, text="Clientes")

    aba_destinos = CrudTab(
        notebook,
        campos=[
            {"key": "nome", "label": "Nome do destino", "kind": "texto"},
            {"key": "pais", "label": "País", "kind": "texto"},
            {"key": "preco", "label": "Preço", "kind": "texto"},
        ],
        listar_fn=supabase_client.listar_destinos,
        criar_fn=lambda nome, pais, preco: supabase_client.criar_destino(nome, pais, float(preco)),
        atualizar_fn=lambda id_, nome, pais, preco: supabase_client.atualizar_destino(id_, nome, pais, float(preco)),
        excluir_fn=supabase_client.excluir_destino,
    )
    notebook.add(aba_destinos, text="Destinos")

    def opcoes_clientes():
        return [(f'{c["nome"]} (id {c["id"]})', c["id"]) for c in supabase_client.listar_clientes()]

    def opcoes_destinos():
        return [(f'{d["nome"]}/{d["pais"]} (id {d["id"]})', d["id"]) for d in supabase_client.listar_destinos()]

    aba_vendas = CrudTab(
        notebook,
        campos=[
            {"key": "cliente_id", "label": "Cliente", "kind": "select", "opcoes_fn": opcoes_clientes},
            {"key": "destino_id", "label": "Destino", "kind": "select", "opcoes_fn": opcoes_destinos},
            {"key": "data_viagem", "label": "Data da viagem (AAAA-MM-DD)", "kind": "texto"},
        ],
        listar_fn=supabase_client.listar_vendas,
        criar_fn=supabase_client.criar_venda,
        atualizar_fn=supabase_client.atualizar_venda,
        excluir_fn=supabase_client.excluir_venda,
    )
    notebook.add(aba_vendas, text="Vendas")

    root.mainloop()


if __name__ == "__main__":
    main()
