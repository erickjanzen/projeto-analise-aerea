"""
Gerencia as "viagens salvas": rotas nomeadas pelo usuário
(ex: "europa" -> GRU -> LIS) para facilitar consultas recorrentes.
"""

import json

import config

VIAGENS_PATH = config.BASE_DIR / "viagens.json"


def carregar_viagens() -> dict:
    if VIAGENS_PATH.exists():
        with open(VIAGENS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def salvar_viagens(viagens: dict) -> None:
    with open(VIAGENS_PATH, "w", encoding="utf-8") as f:
        json.dump(viagens, f, indent=2, ensure_ascii=False)


def adicionar_ou_editar(nome: str, origem: str, destino: str, moeda: str) -> None:
    viagens = carregar_viagens()
    viagens[nome] = {
        "origem": origem.strip().upper(),
        "destino": destino.strip().upper(),
        "moeda": moeda.strip().lower(),
    }
    salvar_viagens(viagens)


def remover(nome: str) -> bool:
    viagens = carregar_viagens()
    if nome in viagens:
        del viagens[nome]
        salvar_viagens(viagens)
        return True
    return False


def obter(nome: str) -> dict | None:
    return carregar_viagens().get(nome)