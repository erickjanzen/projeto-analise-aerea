"""
Controla quantas requests já foram feitas no mês corrente,
para nunca estourar o limite do plano gratuito da API.
"""

import json
from datetime import date
from pathlib import Path

import config


def _mes_atual() -> str:
    return date.today().strftime("%Y-%m")


def _carregar() -> dict:
    if config.REQUEST_LOG_PATH.exists():
        with open(config.REQUEST_LOG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def _salvar(dados: dict) -> None:
    with open(config.REQUEST_LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2)


def pode_fazer_request() -> bool:
    dados = _carregar()
    usados = dados.get(_mes_atual(), 0)
    return usados < config.MONTHLY_REQUEST_LIMIT


def registrar_request() -> int:
    """Registra que uma request foi feita agora. Retorna o total usado no mês."""
    dados = _carregar()
    mes = _mes_atual()
    dados[mes] = dados.get(mes, 0) + 1
    _salvar(dados)
    return dados[mes]


def requests_usadas_no_mes() -> int:
    return _carregar().get(_mes_atual(), 0)