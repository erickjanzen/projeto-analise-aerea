"""
Monitor de preços de passagens aéreas.

Uso interativo (menu):
    python main.py

Uso direto (bom para agendar no cron/Task Scheduler):
    python main.py consultar NOME
    python main.py historico NOME
    python main.py listar
    python main.py adicionar NOME ORIGEM DESTINO MOEDA
    python main.py remover NOME
"""

import argparse
import sys

import api_client
import config
import request_tracker
import storage
import trips


def linha(texto: str = "") -> None:
    print(texto)


def cabecalho(titulo: str) -> None:
    linha("=" * 60)
    linha(f"  {titulo}")
    linha("=" * 60)


# --------------------------------------------------------------------------
# Ações principais (usadas tanto pelo menu quanto pelos comandos diretos)
# --------------------------------------------------------------------------

def mostrar_historico(origem: str, destino: str) -> None:
    melhor = storage.melhor_preco_historico(origem, destino)
    recentes = storage.ultimos_registros(origem, destino, limite=10)

    linha()
    if melhor:
        linha(f"🏆 MELHOR PREÇO JÁ REGISTRADO: {melhor['preco']:.2f} {melhor['moeda'].upper()}")
        linha(f"   Companhia: {melhor['companhia'] or '-'}  |  Ida: {melhor['data_ida'] or '-'}")
        linha(f"   Coletado em: {melhor['coletado_em']}")
    else:
        linha("Ainda não há histórico salvo para esta rota.")

    linha()
    linha("Últimas coletas:")
    linha("-" * 60)
    if not recentes:
        linha("  (nenhum registro ainda)")
    for r in recentes:
        linha(f"  {r['coletado_em'][:19]}  |  {r['preco']:.2f} {r['moeda'].upper()}  |  {r['companhia'] or '-'}")
    linha("-" * 60)


def executar_consulta(origem: str, destino: str, moeda: str) -> None:
    if not request_tracker.pode_fazer_request():
        linha("⚠️  Limite mensal de requests atingido. Nenhuma nova consulta foi feita.")
        linha("    Mostrando apenas o histórico já salvo:")
        mostrar_historico(origem, destino)
        return

    try:
        voos = api_client.buscar_menores_precos(origem, destino, moeda)
    except api_client.ApiError as e:
        linha(f"Erro ao consultar a API: {e}")
        sys.exit(1)
    except Exception as e:
        linha(f"Erro inesperado na requisição: {e}")
        sys.exit(1)

    usados = request_tracker.registrar_request()

    if not voos:
        linha("A API não retornou nenhum voo para essa rota no momento.")
    else:
        storage.salvar_voos(voos, origem, destino, moeda)
        linha(f"✅ {len(voos)} oferta(s) coletada(s) e salva(s) no histórico.")

    linha(f"📊 Requests usadas neste mês: {usados}/{config.MONTHLY_REQUEST_LIMIT}")
    mostrar_historico(origem, destino)


def listar_viagens() -> dict:
    viagens = trips.carregar_viagens()
    cabecalho("VIAGENS SALVAS")
    if not viagens:
        linha("  (nenhuma viagem salva ainda)")
    for nome, dados in viagens.items():
        linha(f"  [{nome}]  {dados['origem']} -> {dados['destino']}  ({dados['moeda'].upper()})")
    linha()
    return viagens


def obter_viagem_ou_sair(nome: str) -> dict:
    viagem = trips.obter(nome)
    if not viagem:
        linha(f"Viagem '{nome}' não encontrada. Use 'python main.py listar' para ver as salvas.")
        sys.exit(1)
    return viagem


# --------------------------------------------------------------------------
# Comandos diretos (não interativos) — bons para agendar no cron
# --------------------------------------------------------------------------

def cmd_consultar(args) -> None:
    viagem = obter_viagem_ou_sair(args.nome)
    cabecalho(f"CONSULTANDO: {args.nome}  |  {viagem['origem']} -> {viagem['destino']}")
    executar_consulta(viagem["origem"], viagem["destino"], viagem["moeda"])


def cmd_historico(args) -> None:
    viagem = obter_viagem_ou_sair(args.nome)
    cabecalho(f"HISTÓRICO: {args.nome}  |  {viagem['origem']} -> {viagem['destino']}")
    mostrar_historico(viagem["origem"], viagem["destino"])


def cmd_listar(_args) -> None:
    listar_viagens()


def cmd_adicionar(args) -> None:
    trips.adicionar_ou_editar(args.nome, args.origem, args.destino, args.moeda)
    linha(f"✅ Viagem '{args.nome}' salva: {args.origem.upper()} -> {args.destino.upper()} ({args.moeda.upper()})")


def cmd_remover(args) -> None:
    if trips.remover(args.nome):
        linha(f"Viagem '{args.nome}' removida com sucesso.")
    else:
        linha(f"Viagem '{args.nome}' não encontrada.")


# --------------------------------------------------------------------------
# Menu interativo
# --------------------------------------------------------------------------

def menu_adicionar_interativo() -> None:
    linha()
    nome = input("Nome para essa viagem (ex: europa): ").strip()
    origem = input("Código IATA de origem (ex: GRU): ").strip()
    destino = input("Código IATA de destino (ex: LIS): ").strip()
    moeda = input("Moeda (ex: brl, usd, eur) [brl]: ").strip() or "brl"

    if not nome or not origem or not destino:
        linha("Nome, origem e destino são obrigatórios. Nada foi salvo.")
        return

    trips.adicionar_ou_editar(nome, origem, destino, moeda)
    linha(f"✅ Viagem '{nome}' salva: {origem.upper()} -> {destino.upper()} ({moeda.upper()})")


def menu_remover_interativo() -> None:
    viagens = listar_viagens()
    if not viagens:
        return
    nome = input("Nome da viagem a remover: ").strip()
    if trips.remover(nome):
        linha(f"Viagem '{nome}' removida com sucesso.")
    else:
        linha(f"Viagem '{nome}' não encontrada.")


def menu_escolher_viagem() -> dict | None:
    viagens = listar_viagens()
    if not viagens:
        linha("Cadastre uma viagem primeiro (opção 3 do menu).")
        return None
    nome = input("Nome da viagem: ").strip()
    viagem = viagens.get(nome)
    if not viagem:
        linha(f"Viagem '{nome}' não encontrada.")
        return None
    viagem["_nome"] = nome
    return viagem


def rodar_menu() -> None:
    while True:
        linha()
        cabecalho("MONITOR DE PASSAGENS AÉREAS")
        linha("1) Consultar preço agora (gasta 1 request)")
        linha("2) Ver histórico de uma viagem salva")
        linha("3) Adicionar nova viagem")
        linha("4) Editar viagem existente")
        linha("5) Remover viagem")
        linha("6) Listar viagens salvas")
        linha("0) Sair")
        opcao = input("\nEscolha uma opção: ").strip()

        if opcao == "1":
            viagem = menu_escolher_viagem()
            if viagem:
                executar_consulta(viagem["origem"], viagem["destino"], viagem["moeda"])
        elif opcao == "2":
            viagem = menu_escolher_viagem()
            if viagem:
                mostrar_historico(viagem["origem"], viagem["destino"])
        elif opcao == "3":
            menu_adicionar_interativo()
        elif opcao == "4":
            linha("Para editar, informe o mesmo nome com os novos dados:")
            menu_adicionar_interativo()
        elif opcao == "5":
            menu_remover_interativo()
        elif opcao == "6":
            listar_viagens()
        elif opcao == "0":
            linha("Até mais!")
            break
        else:
            linha("Opção inválida.")


# --------------------------------------------------------------------------
# Entrada do programa
# --------------------------------------------------------------------------

def main() -> None:
    storage.inicializar_banco()

    parser = argparse.ArgumentParser(description="Monitor de preços de passagens aéreas")
    subparsers = parser.add_subparsers(dest="comando")

    p_consultar = subparsers.add_parser("consultar", help="Consulta o preço agora para uma viagem salva")
    p_consultar.add_argument("nome")
    p_consultar.set_defaults(func=cmd_consultar)

    p_historico = subparsers.add_parser("historico", help="Mostra o histórico de uma viagem salva")
    p_historico.add_argument("nome")
    p_historico.set_defaults(func=cmd_historico)

    p_listar = subparsers.add_parser("listar", help="Lista as viagens salvas")
    p_listar.set_defaults(func=cmd_listar)

    p_adicionar = subparsers.add_parser("adicionar", help="Adiciona ou edita uma viagem salva")
    p_adicionar.add_argument("nome")
    p_adicionar.add_argument("origem")
    p_adicionar.add_argument("destino")
    p_adicionar.add_argument("moeda", nargs="?", default="brl")
    p_adicionar.set_defaults(func=cmd_adicionar)

    p_remover = subparsers.add_parser("remover", help="Remove uma viagem salva")
    p_remover.add_argument("nome")
    p_remover.set_defaults(func=cmd_remover)

    args = parser.parse_args()

    if args.comando is None:
        rodar_menu()
    else:
        args.func(args)


if __name__ == "__main__":
    main()