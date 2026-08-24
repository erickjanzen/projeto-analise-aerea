"""
Cliente da API Travelpayouts (endpoint "prices/cheap").
Documentação: https://travelpayouts.github.io/slate/#search-for-cheap-tickets
"""

from datetime import datetime, timezone

import requests

import config

URL = "https://api.travelpayouts.com/v1/prices/cheap"


class ApiError(Exception):
    pass


def buscar_menores_precos(origin: str = None, destination: str = None, currency: str = None) -> list[dict]:
    """
    Consulta a API e retorna uma lista de voos encontrados, no formato:
    [{"preco": 1234.0, "companhia": "LA", "data_ida": "...", "data_volta": "...", "coletado_em": "..."}]
    """
    if not config.API_TOKEN:
        raise ApiError(
            "Token da API não configurado. Defina TRAVELPAYOUTS_TOKEN no arquivo .env "
            "(veja o README.md -> 'Como conseguir o token')."
        )

    params = {
        "origin": origin or config.ORIGIN,
        "destination": destination or config.DESTINATION,
        "currency": currency or config.CURRENCY,
        "token": config.API_TOKEN,
    }

    resposta = requests.get(URL, params=params, timeout=15)
    resposta.raise_for_status()
    corpo = resposta.json()

    if not corpo.get("success"):
        raise ApiError(f"A API retornou um erro: {corpo}")

    voos = []
    agora = datetime.now().astimezone().isoformat()

    # Formato de retorno: {"data": {"LIS": {"0": {...}, "1": {...}}}}
    destinos = corpo.get("data", {})
    for _codigo_destino, opcoes in destinos.items():
        for _num_escalas, detalhes in opcoes.items():
            voos.append({
                "preco": detalhes.get("price"),
                "companhia": detalhes.get("airline"),
                "numero_voo": detalhes.get("flight_number"),
                "data_ida": detalhes.get("departure_at"),
                "data_volta": detalhes.get("return_at"),
                "coletado_em": agora,
            })

    return voos