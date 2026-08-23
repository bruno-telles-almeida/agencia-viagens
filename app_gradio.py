"""Aplicação web (Gradio) da agência de viagens.

Cadastra clientes, destinos e vendas no Supabase (PostgreSQL) e permite
cadastrar/visualizar comentários dos clientes no MongoDB Atlas.
"""

import pandas as pd
import gradio as gr

from db import mongo_client, supabase_client


def _erro(e: Exception) -> str:
    return f"Erro: {e}"


# ---------- clientes ----------

def cadastrar_cliente(nome: str, email: str):
    if not nome or not email:
        return "Preencha nome e email.", gr.update()
    try:
        supabase_client.criar_cliente(nome, email)
        return "Cliente cadastrado com sucesso.", atualizar_opcoes_clientes()
    except Exception as e:
        return _erro(e), gr.update()


def atualizar_opcoes_clientes():
    try:
        clientes = supabase_client.listar_clientes()
    except Exception:
        clientes = []
    escolhas = [(f'{c["nome"]} ({c["email"]}) - id {c["id"]}', c["id"]) for c in clientes]
    return gr.update(choices=escolhas)


# ---------- destinos ----------

def cadastrar_destino(nome: str, pais: str, preco: float):
    if not nome or not pais or preco is None:
        return "Preencha nome, país e preço.", gr.update()
    try:
        supabase_client.criar_destino(nome, pais, preco)
        return "Destino cadastrado com sucesso.", atualizar_opcoes_destinos()
    except Exception as e:
        return _erro(e), gr.update()


def atualizar_opcoes_destinos():
    try:
        destinos = supabase_client.listar_destinos()
    except Exception:
        destinos = []
    escolhas = [(f'{d["nome"]}/{d["pais"]} (R$ {d["preco"]}) - id {d["id"]}', d["id"]) for d in destinos]
    return gr.update(choices=escolhas)


# ---------- vendas ----------

def cadastrar_venda(cliente_id, destino_id, data_viagem: str):
    if not cliente_id or not destino_id or not data_viagem:
        return "Selecione cliente, destino e informe a data (AAAA-MM-DD)."
    try:
        supabase_client.criar_venda(cliente_id, destino_id, data_viagem)
        return "Venda registrada com sucesso."
    except Exception as e:
        return _erro(e)


# ---------- comentários (MongoDB) ----------

def cadastrar_comentario(cliente_id, destino_id, texto: str):
    if not cliente_id or not destino_id or not texto:
        return "Selecione cliente, destino e escreva o comentário."
    try:
        mongo_client.criar_comentario(cliente_id, destino_id, texto)
        return "Comentário salvo com sucesso."
    except Exception as e:
        return _erro(e)


def ver_comentarios():
    try:
        comentarios = mongo_client.listar_comentarios()
    except Exception as e:
        return pd.DataFrame([{"erro": str(e)}])
    if not comentarios:
        return pd.DataFrame(columns=["cliente_id", "destino_id", "texto", "data"])
    return pd.DataFrame(comentarios)[["cliente_id", "destino_id", "texto", "data"]]


with gr.Blocks(title="Agência de Viagens") as demo:
    gr.Markdown("# Agência de Viagens\nCadastro de clientes, destinos, vendas (Supabase) e comentários (MongoDB Atlas).")

    with gr.Tab("Clientes"):
        cli_nome = gr.Textbox(label="Nome")
        cli_email = gr.Textbox(label="Email")
        cli_btn = gr.Button("Cadastrar cliente")
        cli_status = gr.Textbox(label="Status", interactive=False)

    with gr.Tab("Destinos"):
        dest_nome = gr.Textbox(label="Nome do destino")
        dest_pais = gr.Textbox(label="País")
        dest_preco = gr.Number(label="Preço")
        dest_btn = gr.Button("Cadastrar destino")
        dest_status = gr.Textbox(label="Status", interactive=False)

    with gr.Tab("Vendas"):
        venda_cliente = gr.Dropdown(label="Cliente", choices=[])
        venda_destino = gr.Dropdown(label="Destino", choices=[])
        venda_data = gr.Textbox(label="Data da viagem (AAAA-MM-DD)")
        venda_refresh = gr.Button("Atualizar listas de cliente/destino")
        venda_btn = gr.Button("Registrar venda")
        venda_status = gr.Textbox(label="Status", interactive=False)

    with gr.Tab("Comentários"):
        com_cliente = gr.Dropdown(label="Cliente", choices=[])
        com_destino = gr.Dropdown(label="Destino", choices=[])
        com_refresh = gr.Button("Atualizar listas de cliente/destino")
        com_texto = gr.Textbox(label="Comentário sobre a viagem", lines=3)
        com_btn = gr.Button("Enviar comentário")
        com_status = gr.Textbox(label="Status", interactive=False)
        ver_btn = gr.Button("Ver comentários")
        com_tabela = gr.Dataframe(headers=["cliente_id", "destino_id", "texto", "data"], label="Comentários cadastrados")

    cli_btn.click(cadastrar_cliente, [cli_nome, cli_email], [cli_status, venda_cliente])
    cli_btn.click(atualizar_opcoes_clientes, None, com_cliente)

    dest_btn.click(cadastrar_destino, [dest_nome, dest_pais, dest_preco], [dest_status, venda_destino])
    dest_btn.click(atualizar_opcoes_destinos, None, com_destino)

    venda_refresh.click(atualizar_opcoes_clientes, None, venda_cliente)
    venda_refresh.click(atualizar_opcoes_destinos, None, venda_destino)
    venda_btn.click(cadastrar_venda, [venda_cliente, venda_destino, venda_data], venda_status)

    com_refresh.click(atualizar_opcoes_clientes, None, com_cliente)
    com_refresh.click(atualizar_opcoes_destinos, None, com_destino)
    com_btn.click(cadastrar_comentario, [com_cliente, com_destino, com_texto], com_status)
    ver_btn.click(ver_comentarios, None, com_tabela)

    demo.load(atualizar_opcoes_clientes, None, venda_cliente)
    demo.load(atualizar_opcoes_destinos, None, venda_destino)
    demo.load(atualizar_opcoes_clientes, None, com_cliente)
    demo.load(atualizar_opcoes_destinos, None, com_destino)


if __name__ == "__main__":
    demo.launch()
