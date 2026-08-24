# Monitor de Preços de Passagens Aéreas

Projeto em Python que consulta a API da **Travelpayouts**, guarda o histórico de
preços em um banco SQLite local e mostra no terminal o melhor preço já
encontrado para a rota escolhida.

Feito para respeitar um limite de **100 requests/mês** (3 execuções por dia = 90/mês).

---

## 1. Como conseguir o token da API (grátis, sem cartão)

1. Acesse **https://www.travelpayouts.com/** e crie uma conta gratuita (pode ser com Google/Facebook).
2. Depois de logar, vá em **"API"** no menu do painel (ou acesse diretamente
   **https://www.travelpayouts.com/programs/100/tools/api**).
3. Copie o **token** gerado automaticamente para sua conta (é uma string tipo `a1b2c3d4e5f6...`).
4. Não é necessário cartão de crédito nem aprovação manual — o token já vem liberado
   para o endpoint de preços usado neste projeto (`prices/cheap`).

> Obs.: a Travelpayouts é voltada para afiliados de viagem, mas o endpoint de
> consulta de preços é livre para uso, inclusive para projetos pessoais como este.

## 2. Instalação

```bash
cd flight_price_tracker
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Abra o arquivo `.env` e preencha:

```
TRAVELPAYOUTS_TOKEN=seu_token_aqui
ORIGIN=GRU
DESTINATION=LIS
CURRENCY=brl
```

Use códigos IATA de aeroporto (ex: `GRU` = Guarulhos, `LIS` = Lisboa, `JFK` = Nova York).

## 3. Uso

### Modo menu (interativo)

Basta rodar sem argumentos:

```bash
python main.py
```

Você verá um menu para consultar preço, ver histórico, **adicionar, editar ou
remover viagens** — tudo pelo terminal, sem precisar editar arquivos.

### Modo direto (bom para automatizar/agendar)

Cadastrar (ou editar) uma viagem:

```bash
python main.py adicionar europa GRU LIS brl
python main.py adicionar disney GRU MCO usd
```
Rodar de novo com o mesmo nome sobrescreve os dados (é assim que se edita).

Listar viagens salvas:

```bash
python main.py listar
```

Consultar o preço agora (gasta 1 request) de uma viagem salva:

```bash
python main.py consultar europa
```

Ver só o histórico já salvo (sem gastar request):

```bash
python main.py historico europa
```

Remover uma viagem salva:

```bash
python main.py remover disney
```

As viagens ficam guardadas em `viagens.json`, então você pode ter quantas
rotas quiser (lembrando de dividir seu orçamento de 100 requests/mês entre elas).

## 4. Agendar para rodar às 6h, 12h e 18h

### Linux / macOS (cron)

```bash
crontab -e
```

Adicione as linhas (ajuste o caminho do projeto e do python do venv):

```
0 6  * * * cd /caminho/para/flight_price_tracker && ./venv/bin/python main.py consultar europa >> execucao.log 2>&1
0 12 * * * cd /caminho/para/flight_price_tracker && ./venv/bin/python main.py consultar europa >> execucao.log 2>&1
0 18 * * * cd /caminho/para/flight_price_tracker && ./venv/bin/python main.py consultar europa >> execucao.log 2>&1
```

Troque `europa` pelo nome da viagem que você cadastrou com `python main.py adicionar`.

### Windows (Agendador de Tarefas)

1. Abra o **Agendador de Tarefas** → "Criar Tarefa".
2. Na aba **Gatilhos**, crie 3 gatilhos diários: 06:00, 12:00 e 18:00.
3. Na aba **Ações**, escolha "Iniciar um programa":
   - Programa: `C:\caminho\para\flight_price_tracker\venv\Scripts\python.exe`
   - Argumentos: `main.py consultar europa`
   - Iniciar em: `C:\caminho\para\flight_price_tracker`

## 5. Como o limite de requests é protegido

O arquivo `request_log.json` guarda quantas requests já foram feitas no mês
atual. Se o limite (padrão 100, configurável no `.env`) for atingido, o script
**não faz a request** e apenas mostra o histórico já salvo — assim você nunca
estoura o plano gratuito sem querer.

## 6. Estrutura do projeto

```
flight_price_tracker/
├── main.py              # script principal (menu + comandos diretos)
├── trips.py               # gerencia as viagens salvas (viagens.json)
├── api_client.py           # chamada à API da Travelpayouts
├── storage.py               # histórico de preços em SQLite
├── request_tracker.py       # controla quantas requests já foram usadas no mês
├── config.py                # lê as configurações do .env
├── .env.example             # modelo de configuração
├── requirements.txt
├── viagens.json               # criado automaticamente (suas viagens salvas)
└── precos.db                   # criado automaticamente (histórico)
```

## 7. Próximos passos possíveis

- Enviar um alerta (Telegram/e-mail) quando o preço bater um novo recorde.
- Monitorar mais de uma rota (basta dividir o orçamento de requests entre elas).
- Gerar um gráfico da evolução do preço com `matplotlib`.