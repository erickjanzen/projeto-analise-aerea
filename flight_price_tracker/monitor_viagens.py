import os
import smtplib
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv
import requests
import schedule

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# Recupera as credenciais
EMAIL_ORIGEM = os.getenv("EMAIL_ORIGEM")
SENHA_APP = os.getenv("SENHA_APP")
EMAIL_DESTINO = os.getenv("EMAIL_DESTINO")

# Validação para garantir que as variáveis foram carregadas
if not all([EMAIL_ORIGEM, SENHA_APP, EMAIL_DESTINO]):
    raise ValueError(
        "Erro: As credenciais de e-mail não foram encontradas no arquivo .env"
    )

# Lista de IDs das viagens que deseja monitorar
VIAGENS_IDS = ["123", "456", "789"]
API_URL = "https://api.suaempresa.com/viagens/"


def buscar_status_viagens():
    relatorio = []

    for viagem_id in VIAGENS_IDS:
        try:
            # Requisição para buscar os dados da viagem
            response = requests.get(f"{API_URL}{viagem_id}", timeout=10)
            if response.status_code == 200:
                dados = response.json()
                status = dados.get("status", "Desconhecido")
                origem = dados.get("origem", "N/A")
                destino = dados.get("destino", "N/A")
                relatorio.append(
                    f"• **Viagem #{viagem_id}** ({origem} -> {destino}): Status **{status}**"
                )
            else:
                relatorio.append(
                    f"• **Viagem #{viagem_id}**: Erro ao consultar (Status Code: {response.status_code})"
                )
        except Exception as e:
            relatorio.append(
                f"• **Viagem #{viagem_id}**: Falha na conexão - {str(e)}"
            )

    return "\n".join(relatorio)


def enviar_email(corpo_mensagem):
    msg = MIMEMultipart()
    msg["From"] = EMAIL_ORIGEM
    msg["To"] = EMAIL_DESTINO
    msg["Subject"] = "Relatório Diário de Status das Viagens"

    msg.attach(MIMEText(corpo_mensagem, "plain"))

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_ORIGEM, SENHA_APP)
        server.send_message(msg)
        server.quit()
        print("E-mail enviado com sucesso!")
    except Exception as e:
        print(f"Erro ao enviar e-mail: {e}")


def executar_tarefa():
    print("Iniciando verificação de viagens...")
    status_formatado = buscar_status_viagens()

    mensagem = (
        f"Olá,\n\nSegue o resumo atualizado do estado das suas viagens:\n\n"
        f"{status_formatado}\n\nAtenciosamente,\nSistema de Monitoramento"
    )

    enviar_email(mensagem)


# --- Agendamento das execuções ---
schedule.every().day.at("08:00").do(executar_tarefa)
schedule.every().day.at("18:00").do(executar_tarefa)

print(
    "Serviço de monitoramento iniciado. Aguardando horários programados..."
)

while True:
    schedule.run_pending()
    time.sleep(60)