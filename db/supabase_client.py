"""Acesso ao Supabase (PostgreSQL) para as tabelas clientes, destinos e vendas."""

import os

from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()

_client: Client | None = None


def get_client() -> Client:
    global _client
    if _client is None:
        url = os.environ["SUPABASE_URL"]
        key = os.environ["SUPABASE_KEY"]
        _client = create_client(url, key)
    return _client


# ---------- clientes ----------

def listar_clientes() -> list[dict]:
    resp = get_client().table("clientes").select("*").order("id").execute()
    return resp.data


def criar_cliente(nome: str, email: str) -> dict:
    resp = get_client().table("clientes").insert({"nome": nome, "email": email}).execute()
    return resp.data[0]


def atualizar_cliente(id_: int, nome: str, email: str) -> dict:
    resp = (
        get_client()
        .table("clientes")
        .update({"nome": nome, "email": email})
        .eq("id", id_)
        .execute()
    )
    return resp.data[0]


def excluir_cliente(id_: int) -> None:
    get_client().table("clientes").delete().eq("id", id_).execute()


# ---------- destinos ----------

def listar_destinos() -> list[dict]:
    resp = get_client().table("destinos").select("*").order("id").execute()
    return resp.data


def criar_destino(nome: str, pais: str, preco: float) -> dict:
    resp = (
        get_client()
        .table("destinos")
        .insert({"nome": nome, "pais": pais, "preco": preco})
        .execute()
    )
    return resp.data[0]


def atualizar_destino(id_: int, nome: str, pais: str, preco: float) -> dict:
    resp = (
        get_client()
        .table("destinos")
        .update({"nome": nome, "pais": pais, "preco": preco})
        .eq("id", id_)
        .execute()
    )
    return resp.data[0]


def excluir_destino(id_: int) -> None:
    get_client().table("destinos").delete().eq("id", id_).execute()


# ---------- vendas ----------

def listar_vendas() -> list[dict]:
    resp = get_client().table("vendas").select("*").order("id").execute()
    return resp.data


def criar_venda(cliente_id: int, destino_id: int, data_viagem: str) -> dict:
    resp = (
        get_client()
        .table("vendas")
        .insert(
            {
                "cliente_id": cliente_id,
                "destino_id": destino_id,
                "data_viagem": data_viagem,
            }
        )
        .execute()
    )
    return resp.data[0]


def atualizar_venda(id_: int, cliente_id: int, destino_id: int, data_viagem: str) -> dict:
    resp = (
        get_client()
        .table("vendas")
        .update(
            {
                "cliente_id": cliente_id,
                "destino_id": destino_id,
                "data_viagem": data_viagem,
            }
        )
        .eq("id", id_)
        .execute()
    )
    return resp.data[0]


def excluir_venda(id_: int) -> None:
    get_client().table("vendas").delete().eq("id", id_).execute()
