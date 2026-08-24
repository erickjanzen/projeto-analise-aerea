"""
Configurações do projeto.
Lê o token da API e os parâmetros da viagem de variáveis de ambiente
(ou de um arquivo .env, se existir).
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv(path: Path) -> None:
    """Carrega um arquivo .env simples (KEY=VALUE por linha) sem depender de libs externas."""
    if not path.exists():
        return
    for linha in path.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        # Limpa espaços e aspas extras das pontas
        chave = chave.strip()
        valor = valor.strip().strip("'\"")
        os.environ[chave] = valor


_load_dotenv(BASE_DIR / ".env")

# Token da Travelpayouts (ver README.md -> "Como conseguir o token")
API_TOKEN = os.environ.get("TRAVELPAYOUTS_TOKEN", "")

# Parâmetros da viagem que você quer monitorar
ORIGIN = os.environ.get("ORIGIN", "GRU")        # código IATA do aeroporto de origem
DESTINATION = os.environ.get("DESTINATION", "LIS")  # código IATA do aeroporto de destino
CURRENCY = os.environ.get("CURRENCY", "brl")    # brl, usd, eur...

# Limite de requests do plano gratuito (ajuste se seu plano mudar)
MONTHLY_REQUEST_LIMIT = int(os.environ.get("MONTHLY_REQUEST_LIMIT", "10000"))

# Arquivos de dados
DB_PATH = BASE_DIR / "precos.db"
REQUEST_LOG_PATH = BASE_DIR / "request_log.json"