#!/usr/bin/env python3
r"""Extrai licitacoes municipais do TCE-PE, inclusive XML UTF-16.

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


# Leitor seguro: identifica UTF-8/UTF-16 antes de tratar referencias numericas.
# O XML de origem nao e alterado. O fluxo e convertido para UTF-8 em memoria,
# bloco por bloco; por isso o cabecalho XML tambem deve declarar UTF-8.
import io
import re

REFERENCIA_NUMERICA = re.compile(r"&#([xX][0-9a-fA-F]+|[0-9]+);")
CONTROLES_XML_INVALIDOS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")
DECLARACAO_XML = re.compile(r"^(?:\ufeff)?\s*<\?xml\b[^>]*\?>", re.I)
ATRIBUTO_ENCODING = re.compile(r"(\bencoding\s*=\s*)([\"'])(.*?)(\2)", re.I | re.S)


def codigo_xml_valido(numero):
    return (numero in (9, 10, 13) or
            0x20 <= numero <= 0xD7FF or
            0xE000 <= numero <= 0xFFFD or
            0x10000 <= numero <= 0x10FFFF)


def detectar_codificacao(caminho):
    with open(caminho, "rb") as f:
        inicio = f.read(512)
    if inicio.startswith((b"\xff\xfe", b"\xfe\xff")):
        return "utf-16"
    if inicio.startswith(b"\xef\xbb\xbf"):
        return "utf-8-sig"
    if inicio.startswith(b"<\x00?\x00"):
        return "utf-16-le"
    if inicio.startswith(b"\x00<\x00?"):
        return "utf-16-be"
    # Para XML de 8 bits com declaracao explicita.
    cabecalho = inicio.split(b"?>", 1)[0] + b"?>"
    m = re.search(rb"\bencoding\s*=\s*['\"]([A-Za-z0-9._-]+)['\"]", cabecalho, re.I)
    if m:
        return m.group(1).decode("ascii")
    return "utf-8"


class LeitorXmlComReparo:
    """Le XML em streaming, respeitando sua codificacao e preservando o original."""

    def __init__(self, caminho):
        self.codificacao = detectar_codificacao(caminho)
        self.arquivo = open(caminho, "rb")
        self.texto = io.TextIOWrapper(self.arquivo, encoding=self.codificacao,
                                      errors="strict", newline=None)
        self.buffer = bytearray()
        self.pendente = ""
        self.fim = False
        self.inicio = True
        self.referencias_corrigidas = 0
        self.controles_corrigidos = 0

    def _limpar(self, dados):
        def converter(match):
            ref = match.group(1)
            base = 16 if ref[:1] in ("x", "X") else 10
            digitos = ref[1:] if base == 16 else ref
            numero = int(digitos, base)
            if codigo_xml_valido(numero):
                return match.group(0)
            self.referencias_corrigidas += 1
            return " "

        dados = REFERENCIA_NUMERICA.sub(converter, dados)
        self.controles_corrigidos += len(CONTROLES_XML_INVALIDOS.findall(dados))
        return CONTROLES_XML_INVALIDOS.sub(" ", dados)

    def read(self, tamanho=16384):
        if tamanho is None or tamanho < 0:
            tamanho = 65536
        if tamanho == 0:
            return b""
        while len(self.buffer) < tamanho and not self.fim:
            bloco = self.texto.read(65536)
            if bloco:
                dados = self.pendente + bloco
                # Se a referencia XML cortou no limite do bloco, aguardar.
                ultimo_amp = dados.rfind("&")
                if ultimo_amp != -1 and ";" not in dados[ultimo_amp:]:
                    self.pendente = dados[ultimo_amp:]
                    dados = dados[:ultimo_amp]
                    if len(self.pendente) > 4096:
                        dados += self.pendente
                        self.pendente = ""
                else:
                    self.pendente = ""
                if self.inicio:
                    self.inicio = False
                    dados = dados.lstrip("\ufeff")
                    # O fluxo de saida e UTF-8, mesmo se a origem for UTF-16.
                    m = DECLARACAO_XML.match(dados)
                    if m:
                        declaracao = m.group(0)
                        nova = ATRIBUTO_ENCODING.sub(lambda x: x.group(1) + x.group(2) +
                                                      "UTF-8" + x.group(2), declaracao)
                        dados = nova + dados[m.end():]
                self.buffer.extend(self._limpar(dados).encode("utf-8"))
            else:
                if self.pendente:
                    self.buffer.extend(self._limpar(self.pendente).encode("utf-8"))
                self.pendente = ""
                self.fim = True
        resposta = bytes(self.buffer[:tamanho])
        del self.buffer[:tamanho]
        return resposta

    def close(self):
        self.texto.close()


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
    leitor_corrigido = LeitorXmlComReparo(xml)
    print(f"Codificacao detectada: {leitor_corrigido.codificacao}", flush=True)
    try:
        contexto = ET.iterparse(leitor_corrigido, events=("start", "end"))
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
        raise ValueError(f"Nao consegui ler XML mesmo com reparo e codificacao correta: {e}") from e
    finally:
        leitor_corrigido.close()

    print("\nAJUSTES DURANTE A LEITURA (XML original preservado):")
    print(f"  referencias_numericas_invalidas: {leitor_corrigido.referencias_corrigidas}")
    print(f"  caracteres_controle_invalidos: {leitor_corrigido.controles_corrigidos}")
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
        print("Uso: python extrair_licitacoes_municipais_xml_corrigido_v2.py 2022")
        raise SystemExit(1)
    try:
        executar(int(sys.argv[1]))
    except (ValueError, OSError, csv.Error, UnicodeError, LookupError) as erro:
        print(f"\nERRO: {erro}")
        raise SystemExit(1)
