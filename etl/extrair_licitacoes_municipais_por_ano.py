#!/usr/bin/env python3
r"""Extrai licitacoes municipais do TCE-PE, um ano de cada vez (2019+).

Sem bibliotecas extras e sem alterar XML ou PostgreSQL.

Usar no CMD, dentro da pasta ProjetoFBD:
  python "Licitacoes\Backup\TomeConta\Licitacoes\extrair_licitacoes_municipais_por_ano.py" 2019

Pre-requisitos:
  - XML do ano ao lado deste script, ex.: SCA_LicitacoesDetalhes_2019.xml
  - UG.xml em Informacoes_Basicas\Backup\TomeConta\Informacoes_Basicas\UG.xml
  - licitacoes_municipais_2018.csv (ja importado) ao lado deste script.
  - Para 2020+, gerar antes o CSV de todos os anos anteriores.

Protecoes: valida UGs, ano, tipos de coluna, repeticoes dentro do ano,
chaves ja usadas em anos anteriores e divergencias nos dados; em caso de
conflito, nao cria CSV para importacao.
"""

import csv
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

COLUNAS = [
    "id_licitacao", "codigo_processo", "modalidade", "ano",
    "situacao", "id_unidade_gestora",
]


def nome_tag(tag):
    return tag.rsplit("}", 1)[-1]


def campos_xml(elem):
    return {nome_tag(f.tag): (f.text or "").strip() for f in elem if len(f) == 0}


def ler_ugs_municipais(caminho):
    raiz = ET.parse(caminho).getroot()
    ids = set()
    for elem in raiz.iter():
        if nome_tag(elem.tag) != "UG" or not list(elem):
            continue
        d = campos_xml(elem)
        if d.get("ESFERA", "").casefold() != "municipal":
            continue
        if d.get("UNIFED", "").upper() != "PE":
            continue
        texto = d.get("ID_UNIDADE_GESTORA", "")
        if texto.isdecimal():
            ids.add(int(texto))
    return ids


def ler_ids_anteriores(pasta, ano):
    """Exige sequencia completa de CSVs para nao reutilizar IDs por engano."""
    ids = set()
    for anterior in range(2018, ano):
        csv_anterior = pasta / f"licitacoes_municipais_{anterior}.csv"
        if not csv_anterior.is_file():
            raise ValueError(
                f"Falta o arquivo do ano {anterior}: {csv_anterior.name}. "
                "Processe os anos em ordem, comecando por 2019."
            )
        with csv_anterior.open("r", encoding="utf-8-sig", newline="") as f:
            leitor = csv.DictReader(f)
            if not leitor.fieldnames or "id_licitacao" not in leitor.fieldnames:
                raise ValueError(f"CSV anterior sem coluna id_licitacao: {csv_anterior.name}")
            for linha in leitor:
                texto = (linha.get("id_licitacao") or "").strip()
                if not texto.isdecimal():
                    raise ValueError(f"ID invalido em {csv_anterior.name}: {texto!r}")
                identificador = int(texto)
                if identificador in ids:
                    raise ValueError(
                        f"ID duplicado entre CSVs anteriores: {identificador}. "
                        "Revise os anos ja gerados antes de continuar."
                    )
                ids.add(identificador)
    return ids


def executar(ano):
    pasta = Path(__file__).resolve().parent
    xml = pasta / f"SCA_LicitacoesDetalhes_{ano}.xml"
    saida = pasta / f"licitacoes_municipais_{ano}.csv"
    ug = Path.cwd() / "Informacoes_Basicas" / "Backup" / "TomeConta" / "Informacoes_Basicas" / "UG.xml"

    if not xml.is_file():
        raise ValueError(f"XML nao encontrado: {xml}")
    if not ug.is_file():
        raise ValueError(
            f"UG.xml nao encontrado: {ug}. "
            "Abra o CMD dentro da pasta ProjetoFBD antes de executar."
        )
    if saida.exists():
        raise ValueError(
            f"O CSV {saida.name} ja existe. Nao vou sobrescrever. "
            "Verifique se ja foi gerado e/ou importado."
        )

    ids_ugs = ler_ugs_municipais(ug)
    if not ids_ugs:
        raise ValueError("Nenhuma UG municipal de Pernambuco encontrada no UG.xml.")
    ids_anteriores = ler_ids_anteriores(pasta, ano)
    print(f"Ano: {ano}")
    print(f"UGs municipais de PE: {len(ids_ugs)}")
    print(f"IDs de licitacoes em CSVs anteriores: {len(ids_anteriores)}")
    print(f"Arquivo: {xml.name} ({xml.stat().st_size / 1024 / 1024:.1f} MB)", flush=True)

    stats = {"registros_examinados": 0, "fora_do_recorte_municipal": 0,
             "outro_ano": 0, "campos_invalidos": 0,
             "repetidos_no_mesmo_ano": 0, "conflitos_de_metadados": 0,
             "ids_ja_utilizados_em_anos_anteriores": 0}
    licitacoes = {}  # id_licitacao -> tupla para validar dados de linhas repetidas
    conflitos = []
    try:
        contexto = ET.iterparse(xml, events=("start", "end"))
        _, raiz = next(contexto)
        for evento, elem in contexto:
            if evento != "end":
                continue
            tag = nome_tag(elem.tag)
            if elem is raiz or not tag.startswith("VW_SCA_LicitacoesDetalhes"):
                continue
            d = campos_xml(elem)
            elem.clear()
            raiz.clear()
            stats["registros_examinados"] += 1

            ug_txt = d.get("codigoUG", "")
            if not ug_txt.isdecimal() or int(ug_txt) not in ids_ugs:
                stats["fora_do_recorte_municipal"] += 1
                continue

            codigo = d.get("codigoPL", "")
            processo = d.get("NumeroProcesso", "")
            modalidade = d.get("NomeModalidade", "")
            situacao = d.get("SituacaoLicitacao", "")
            ano_txt = d.get("AnoModalidade") or d.get("AnoProcesso") or ""
            if not ano_txt.isdecimal():
                stats["campos_invalidos"] += 1
                continue
            if int(ano_txt) != ano:
                stats["outro_ano"] += 1
                continue
            if not (codigo.isdecimal() and 0 < int(codigo) <= 2147483647
                    and processo and len(processo) <= 50
                    and len(modalidade) <= 50 and len(situacao) <= 50):
                stats["campos_invalidos"] += 1
                continue

            id_lic = int(codigo)
            tupla = (id_lic, processo, modalidade, ano, situacao, int(ug_txt))
            if id_lic in ids_anteriores:
                stats["ids_ja_utilizados_em_anos_anteriores"] += 1
                if len(conflitos) < 10:
                    conflitos.append(f"ID {id_lic} ja aparece em CSV de ano anterior")
                continue
            if id_lic in licitacoes:
                stats["repetidos_no_mesmo_ano"] += 1
                if licitacoes[id_lic] != tupla:
                    stats["conflitos_de_metadados"] += 1
                    if len(conflitos) < 10:
                        conflitos.append(f"ID {id_lic} tem informacoes divergentes dentro de {ano}")
                continue
            licitacoes[id_lic] = tupla

    except ET.ParseError as e:
        raise ValueError(f"Nao consegui ler XML: {e}") from e

    print("\nRESUMO:")
    for chave, valor in stats.items():
        print(f"  {chave}: {valor}")
    print(f"  licitacoes_unicas_validas: {len(licitacoes)}")

    if stats["registros_examinados"] == 0:
        raise ValueError("Nao encontrei registros VW_SCA_LicitacoesDetalhes no XML.")
    if stats["conflitos_de_metadados"] or stats["ids_ja_utilizados_em_anos_anteriores"]:
        print("\nCONFLITOS (exemplos):")
        for item in conflitos:
            print("  " + item)
        raise ValueError("Dados conflitantes: NAO foi criado CSV. Envie este resumo para revisarmos.")
    if not licitacoes:
        raise ValueError("Nenhuma licitacao foi selecionada. Confira o arquivo e o recorte.")

    with saida.open("x", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUNAS)
        w.writerows(licitacoes.values())
    print(f"\nCSV criado: {saida}")
    print("Confirme a contagem e os conflitos antes de importar no pgAdmin.")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].isdecimal() or int(sys.argv[1]) < 2019:
        print("Uso: python extrair_licitacoes_municipais_por_ano.py 2019")
        raise SystemExit(1)
    try:
        executar(int(sys.argv[1]))
    except (ValueError, OSError, csv.Error) as erro:
        print(f"\nERRO: {erro}")
        raise SystemExit(1)
