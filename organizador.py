"""Separa os arquivos de uma pasta pela extensão.

A simulação usa a mesma escolha de nomes da execução. Assim, se já houver
um clipe em Videos, a prévia mostra o sufixo que o próximo vai receber.
"""

import argparse
import json
import logging
import shutil
import sys
from collections import Counter
from pathlib import Path

PASTA_PADRAO_OUTROS = "Outros"
ARQUIVO_LOG = "organizador.log"
ARQUIVO_HISTORICO = ".organizador-historico.json"
# O navegador ainda pode estar gravando esses arquivos.
EXTENSOES_TEMPORARIAS = {".crdownload", ".part", ".partial", ".download", ".tmp"}

REGRAS_PADRAO = {
    "Imagens": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp"],
    "Documentos": [".pdf", ".doc", ".docx", ".txt", ".odt", ".rtf", ".md"],
    "Planilhas": [".xls", ".xlsx", ".csv", ".ods"],
    "Apresentacoes": [".ppt", ".pptx", ".odp"],
    "Compactados": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Instaladores": [".exe", ".msi", ".deb", ".dmg"],
    "Audio": [".mp3", ".wav", ".ogg", ".flac", ".m4a"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov", ".webm"],
    "Codigo": [".c", ".h", ".py", ".js", ".html", ".css", ".json", ".sql"],
}

log = logging.getLogger("organizador")


def carregar_regras(caminho=None):
    """Retorna um dicionário extensão -> pasta de destino."""
    regras = REGRAS_PADRAO
    if caminho:
        with open(caminho, encoding="utf-8") as f:
            regras = json.load(f)

    mapa = {}
    for pasta, extensoes in regras.items():
        for ext in extensoes:
            ext = ext.lower()
            if not ext.startswith("."):
                ext = "." + ext
            mapa[ext] = pasta
    return mapa


def destino_para(arquivo, mapa):
    """Nome da subpasta onde o arquivo deve ficar."""
    return mapa.get(arquivo.suffix.lower(), PASTA_PADRAO_OUTROS)


def caminho_livre(destino):
    """Se já existir um arquivo com esse nome, gera 'nome (1).ext', 'nome (2).ext'..."""
    if not destino.exists():
        return destino
    n = 1
    while True:
        candidato = destino.with_name(f"{destino.stem} ({n}){destino.suffix}")
        if not candidato.exists():
            return candidato
        n += 1


def organizar(pasta, mapa, executar=False):
    """Organiza os arquivos da pasta. Retorna um Counter com quantos foram para cada subpasta."""
    pasta = Path(pasta)
    resumo = Counter()
    movimentos = []

    for arquivo in sorted(pasta.iterdir()):
        # Ignora subpastas, arquivos ocultos e o próprio log
        if not arquivo.is_file() or arquivo.name.startswith(".") or arquivo.name == ARQUIVO_LOG:
            continue
        if arquivo.suffix.lower() in EXTENSOES_TEMPORARIAS:
            log.info("IGNORADO %s (download em andamento)", arquivo.name)
            continue

        subpasta = destino_para(arquivo, mapa)
        destino = caminho_livre(pasta / subpasta / arquivo.name)

        if executar:
            destino.parent.mkdir(exist_ok=True)
            shutil.move(str(arquivo), str(destino))
            movimentos.append({"origem": arquivo.name, "destino": destino.relative_to(pasta).as_posix()})
            log.info("MOVIDO   %s -> %s", arquivo.name, destino.relative_to(pasta))
        else:
            log.info("SIMULADO %s -> %s", arquivo.name, destino.relative_to(pasta))

        resumo[subpasta] += 1

    if movimentos:
        salvar_historico(pasta, movimentos)
    return resumo


def salvar_historico(pasta, movimentos):
    """Guarda o que foi movido na última execução, para permitir desfazer."""
    caminho = Path(pasta) / ARQUIVO_HISTORICO
    caminho.write_text(json.dumps(movimentos, indent=2, ensure_ascii=False), encoding="utf-8")


def desfazer(pasta):
    """Devolve os arquivos da última execução para o lugar original. Retorna quantos voltaram."""
    pasta = Path(pasta)
    caminho = pasta / ARQUIVO_HISTORICO
    if not caminho.exists():
        log.info("Nada para desfazer: nenhuma organização registrada nesta pasta.")
        return 0

    devolvidos = 0
    pastas_usadas = set()
    for mov in json.loads(caminho.read_text(encoding="utf-8")):
        atual, original = pasta / mov["destino"], pasta / mov["origem"]
        if not atual.exists():
            log.warning("NÃO ACHEI %s (foi apagado ou movido?)", mov["destino"])
            continue
        original = caminho_livre(original)
        shutil.move(str(atual), str(original))
        pastas_usadas.add(atual.parent)
        log.info("DEVOLVIDO %s -> %s", mov["destino"], original.name)
        devolvidos += 1

    for subpasta in pastas_usadas:  # remove só as subpastas que ficaram vazias
        if subpasta.is_dir() and not any(subpasta.iterdir()):
            subpasta.rmdir()
    caminho.unlink()
    return devolvidos


def configurar_log(pasta):
    log.setLevel(logging.INFO)
    log.handlers.clear()
    formato = logging.Formatter("%(asctime)s  %(message)s", "%Y-%m-%d %H:%M:%S")

    tela = logging.StreamHandler(sys.stdout)
    tela.setFormatter(formato)
    log.addHandler(tela)

    arquivo = logging.FileHandler(Path(pasta) / ARQUIVO_LOG, encoding="utf-8")
    arquivo.setFormatter(formato)
    log.addHandler(arquivo)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Separa os arquivos por extensão. Sem --executar, você só confere os destinos.",
        epilog=(
            'Exemplo no Windows ou Linux\n'
            '  python organizador.py "~/Downloads"\n'
            '  python organizador.py "~/Downloads" --executar\n'
            '  python organizador.py "~/Downloads" --desfazer'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("pasta", help="pasta com os arquivos soltos, como Downloads")
    parser.add_argument("--executar", action="store_true", help="move os arquivos para as subpastas")
    parser.add_argument("--regras", help="usa este arquivo JSON no lugar das regras padrão")
    parser.add_argument("--desfazer", action="store_true", help="desfaz a última rodada que moveu arquivos")
    args = parser.parse_args(argv)

    pasta = Path(args.pasta).expanduser()
    if not pasta.is_dir():
        print(f"Erro: '{pasta}' não é uma pasta.", file=sys.stderr)
        return 1

    configurar_log(pasta)
    if args.desfazer:
        log.info("Desfazendo a última organização em %s", pasta)
        total = desfazer(pasta)
        log.info("De volta à pasta de origem: %d %s.", total, "arquivo" if total == 1 else "arquivos")
        return 0

    mapa = carregar_regras(args.regras)

    modo = "EXECUÇÃO" if args.executar else "SIMULAÇÃO (nada será movido)"
    log.info("Início: %s | modo: %s", pasta, modo)
    resumo = organizar(pasta, mapa, executar=args.executar)

    total = sum(resumo.values())
    acao = "Total da execução" if args.executar else "Para mover"
    log.info("%s: %d %s.", acao, total, "arquivo" if total == 1 else "arquivos")
    for subpasta, qtd in sorted(resumo.items()):
        log.info("  %-14s %d", subpasta, qtd)
    return 0


if __name__ == "__main__":
    sys.exit(main())
