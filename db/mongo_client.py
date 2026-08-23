"""Acesso ao MongoDB Atlas para a coleção comentarios."""

import os
from datetime import datetime, timezone

import certifi
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.collection import Collection

load_dotenv()

_client: MongoClient | None = None


def get_collection() -> Collection:
    global _client
    if _client is None:
        uri = os.environ["MONGODB_URI"]
        _client = MongoClient(uri, tlsCAFile=certifi.where())
        _client.admin.command("ping")
    return _client[os.environ.get("MONGODB_DB", "agencia_viagens")]["comentarios"]


def criar_comentario(cliente_id: int, destino_id: int, texto: str) -> dict:
    doc = {
        "cliente_id": cliente_id,
        "destino_id": destino_id,
        "texto": texto,
        "data": datetime.now(timezone.utc).isoformat(),
    }
    get_collection().insert_one(doc)
    return doc


def listar_comentarios() -> list[dict]:
    docs = list(get_collection().find({}).sort("data", -1))
    for doc in docs:
        doc["_id"] = str(doc["_id"])
    return docs
