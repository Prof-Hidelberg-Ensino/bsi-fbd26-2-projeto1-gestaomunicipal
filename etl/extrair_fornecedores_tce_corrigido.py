"""Extrai fornecedores do XML SCA_Pessoa.xml do TCE-PE em formato CSV.

Uso no Windows, com ambos os arquivos na mesma pasta:
    py extrair_fornecedores_tce_corrigido.py SCA_Pessoa.xml 500

A amostra gerada nao comprova a importacao completa do projeto.
Nenhum dado e inventado: fornecedores sem CPF/CNPJ completo e nome sao ignorados.
"""
import csv
import re
import sys
from pathlib import Path
from xml.etree.ElementTree import iterparse, ParseError


def normalizar_tag(tag):
    return re.sub(r"[^A-Z0-9]", "", tag.rsplit("}", 1)[-1].upper())


def campos_diretos(elem):
    campos = {normalizar_tag(k): (v or "").strip() for k, v in elem.attrib.items()}
    for filho in elem:
        # Apenas campos simples diretos. Preservamos os filhos ate terminar o registro.
        if len(filho) == 0:
            campos[normalizar_tag(filho.tag)] = (filho.text or "").strip()
    return campos


def primeiro(campos, aliases):
    for chave in aliases:
        valor = campos.get(chave, "")
        if valor:
            return valor
    return ""


DOC = ("CPFCNPJ", "CPFCNPJPESSOA", "CPFCNPJFORNECEDOR", "CPF", "CNPJ", "DOCUMENTO", "DOCUMENTOFAVORECIDO")
NOME = ("NOME", "NOMEPESSOA", "NOMERAZAOSOCIAL", "RAZAOSOCIAL", "NOMEFORNECEDOR", "NOMECONTRATADO")


def executar(xml, limite):
    xml = Path(xml)
    if not xml.is_file():
        raise FileNotFoundError(f"Arquivo nao encontrado: {xml}")
    destino = xml.with_name("fornecedores.csv")
    vistos = set()
    raiz = None
    analisados = 0
    exportados = 0
    descartados = 0

    with destino.open("w", encoding="utf-8-sig", newline="") as saida:
        writer = csv.writer(saida)
        writer.writerow(["id_fornecedor", "cnpj_cpf", "nome_razao_social"])
        for evento, elem in iterparse(str(xml), events=("start", "end")):
            if evento == "start":
                if raiz is None:
                    raiz = elem
                continue
            if elem is raiz:
                continue

            campos = campos_diretos(elem)
            # Nao apague os campos de uma pessoa antes de examinar o registro-pai.
            if not any(k in campos for k in DOC) or not any(k in campos for k in NOME):
                continue

            analisados += 1
            doc = re.sub(r"\D", "", primeiro(campos, DOC))
            nome = primeiro(campos, NOME).strip()
            if len(doc) not in (11, 14) or len(set(doc)) == 1 or not nome or doc in vistos:
                descartados += 1
            else:
                vistos.add(doc)
                exportados += 1
                writer.writerow([exportados, doc, nome[:150]])
            # Limpeza de memoria apenas apos utilizar os valores do registro.
            elem.clear()
            if raiz is not None:
                raiz.clear()
            if exportados >= limite:
                break
    print(f"Registros examinados: {analisados}")
    print(f"Fornecedores exportados: {exportados}")
    print(f"Registros descartados: {descartados}")
    print(f"Arquivo CSV: {destino.resolve()}")
    if analisados == 0:
        print("ATENCAO: nao foi encontrado registro com os nomes de campos esperados.")
        print("Nao importe o CSV vazio. Precisaremos conferir a estrutura do XML.")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit("Uso: py extrair_fornecedores_tce_corrigido.py SCA_Pessoa.xml [limite]")
    try:
        quantidade = int(sys.argv[2]) if len(sys.argv) == 3 else 500
        if quantidade <= 0:
            raise ValueError("Limite precisa ser positivo")
        executar(sys.argv[1], quantidade)
    except (ValueError, FileNotFoundError, ParseError) as exc:
        sys.exit(f"ERRO: {exc}")
