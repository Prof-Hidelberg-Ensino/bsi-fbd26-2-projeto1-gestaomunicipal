#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""Confere arquivos CSV preparados para a carga de despesas (2018-2024).

COMO EXECUTAR, no CMD aberto em ProjetoFBD:
  python "Despesas\Backup\TomeConta\Despesas\validar_fornecedores_e_vinculos_despesas.py"

Salve este script em ProjetoFBD/Despesas/Backup/TomeConta/Despesas.
Nao altera XML, CSV nem PostgreSQL. Nao exibe CPF/CNPJ.

Checagens:
* IDs e documentos de fornecedor unicos entre amostra, contratos e despesas;
* formato e preenchimento dos novos fornecedores;
* IDs de fornecedor das despesas referenciam um fornecedor nos CSVs;
* IDs de unidade gestora existem no CSV de UGs;
* datas/anos e chaves de origem basicas preenchidas.

Nao verifica se os CSVs foram de fato importados no PostgreSQL;
nao prova ausencia de duplicacao economica ou validade dos CPFs/CNPJs.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parents[4]
DIRETORIO = BASE / 'Despesas' / 'Backup' / 'TomeConta' / 'Despesas'
BASE_FORN = [
    BASE / 'Fornecedores' / 'Backup' / 'TomeConta' / 'Fornecedores' / 'fornecedores.csv',
    BASE / 'Contratos' / 'Backup' / 'TomeConta' / 'Contratos' / 'fornecedores_contratos_novos.csv',
]
CSV_UG = BASE / 'Informacoes_Basicas' / 'Backup' / 'TomeConta' / 'Informacoes_Basicas' / 'unidades_gestoras_pe.csv'
ANOS = list(range(2018, 2025))
RECONCILIADOS = {2018, 2019, 2021, 2022}
CABECALHO_F = ['id_fornecedor', 'cnpj_cpf', 'nome_razao_social']
CABECALHO_D = [
    'data_empenho', 'numero_empenho', 'ano_referencia', 'valor_empenhado',
    'valor_pago', 'funcao', 'subfuncao', 'valor_liquido',
    'id_unidade_gestora', 'id_fornecedor', 'id_contrato', 'id_empenho_origem',
]


def arquivo_despesas(ano):
    extra = '_reconciliadas' if ano in RECONCILIADOS else ''
    return DIRETORIO / f'despesas_municipais_{ano}{extra}.csv'


def obrigatorio(caminho):
    if not caminho.is_file():
        raise ValueError('ARQUIVO AUSENTE: ' + str(caminho))


def ler_csv(caminho, cabecalho=None):
    obrigatorio(caminho)
    arquivo = caminho.open('r', encoding='utf-8-sig', newline='')
    reader = csv.DictReader(arquivo)
    if cabecalho is not None and reader.fieldnames != cabecalho:
        arquivo.close()
        raise ValueError(f'Colunas inesperadas em {caminho.name}: {reader.fieldnames}')
    return arquivo, reader


def identificar_numero(valor):
    valor = (valor or '').strip()
    if not valor.isdecimal():
        return None
    n = int(valor)
    return n if 0 < n <= 2147483647 else None


def documento(valor):
    d = re.sub(r'\D', '', valor or '')
    return d if len(d) in (11, 14) and len(set(d)) > 1 else None


def validar():
    # A tabela unidade_gestora foi importada de unidades_gestoras_pe.csv.
    obrigatorio(CSV_UG)
    unidades = set()
    arq, rd = ler_csv(CSV_UG)
    try:
        if 'id_unidade_gestora' not in (rd.fieldnames or []):
            raise ValueError('id_unidade_gestora ausente no CSV de unidades gestoras.')
        for lin in rd:
            v = identificar_numero(lin.get('id_unidade_gestora'))
            if v is not None:
                unidades.add(v)
    finally:
        arq.close()
    print(f'Unidades gestoras conhecidas no CSV: {len(unidades):,}', flush=True)

    id_para_doc = {}
    doc_para_id = {}
    origem_id = {}
    stats = Counter()
    fontes = BASE_FORN + [DIRETORIO / f'fornecedores_despesas_novos_{ano}.csv' for ano in ANOS]
    print('\n1) Conferindo fornecedores (2018 a 2024)...', flush=True)
    for fonte in fontes:
        f, rd = ler_csv(fonte, CABECALHO_F)
        qtd = 0
        try:
            for numero_linha, lin in enumerate(rd, start=2):
                ident = identificar_numero(lin.get('id_fornecedor'))
                doc = documento(lin.get('cnpj_cpf'))
                nome = (lin.get('nome_razao_social') or '').strip()
                if ident is None or doc is None or not nome or len(nome) > 150:
                    raise ValueError(f'Fornecedor com campos invalidos em {fonte.name}, linha {numero_linha}.')
                if ident in id_para_doc:
                    raise ValueError(f'ID de fornecedor repetido entre CSVs: {fonte.name}, linha {numero_linha}; anterior: {origem_id[ident]}.')
                if doc in doc_para_id:
                    raise ValueError(f'Documento de fornecedor repetido entre CSVs: {fonte.name}, linha {numero_linha}; IDs diferentes ou duplicados.')
                id_para_doc[ident] = doc
                doc_para_id[doc] = ident
                origem_id[ident] = fonte.name
                qtd += 1
        finally:
            f.close()
        stats['fornecedores'] += qtd
        print(f'   {fonte.name}: {qtd:,} fornecedores', flush=True)
    print(f'   TOTAL: {len(id_para_doc):,} fornecedores com IDs e documentos unicos\n', flush=True)

    print('2) Conferindo vinculos de despesas (todos os anos)...', flush=True)
    for ano in ANOS:
        fonte = arquivo_despesas(ano)
        f, rd = ler_csv(fonte, CABECALHO_D)
        cont = Counter()
        exemplos = []
        try:
            for numero_linha, lin in enumerate(rd, start=2):
                cont['despesas'] += 1
                idf = (lin.get('id_fornecedor') or '').strip()
                ug = identificar_numero(lin.get('id_unidade_gestora'))
                if idf:
                    numero_idf = identificar_numero(idf)
                    if numero_idf in id_para_doc:
                        cont['fornecedor_referenciado'] += 1
                    else:
                        cont['fornecedor_inexistente'] += 1
                        if len(exemplos) < 3:
                            exemplos.append(f'linha {numero_linha}: ID fornecedor nao encontrado')
                else:
                    cont['fornecedor_nao_identificado'] += 1
                if ug not in unidades:
                    cont['ug_inexistente'] += 1
                    if len(exemplos) < 3:
                        exemplos.append(f'linha {numero_linha}: unidade gestora nao encontrada')
                if (lin.get('ano_referencia') or '').strip() != str(ano):
                    cont['ano_incorreto'] += 1
                if not (lin.get('id_empenho_origem') or '').strip():
                    cont['id_empenho_vazio'] += 1
                if cont['despesas'] % 500000 == 0:
                    print(f'   {ano}: {cont["despesas"]:,} linhas verificadas...', flush=True)
        finally:
            f.close()
        stats.update(cont)
        print(f'   {ano}: total={cont["despesas"]:,}; com fornecedor={cont["fornecedor_referenciado"]:,}; '
              f'sem fornecedor={cont["fornecedor_nao_identificado"]:,}; '
              f'IDs fornecedores nao encontrados={cont["fornecedor_inexistente"]:,}; '
              f'UGs nao encontradas={cont["ug_inexistente"]:,}', flush=True)
        for exemplo in exemplos:
            print('      AVISO:', exemplo, flush=True)
        if cont['ano_incorreto'] or cont['id_empenho_vazio']:
            print(f'      AVISO: ano incorreto={cont["ano_incorreto"]}; '
                  f'ID empenho vazio={cont["id_empenho_vazio"]}', flush=True)

    print('\nRESULTADO FINAL:')
    for k in ('fornecedores', 'despesas', 'fornecedor_referenciado',
              'fornecedor_nao_identificado', 'fornecedor_inexistente',
              'ug_inexistente', 'ano_incorreto', 'id_empenho_vazio'):
        print(f'  {k}: {stats[k]:,}')
    erros = sum(stats[k] for k in ('fornecedor_inexistente', 'ug_inexistente',
                                   'ano_incorreto', 'id_empenho_vazio'))
    if erros:
        print('\nATENCAO: foram encontradas inconsistencias. NAO IMPORTAR NO PGADMIN.')
        return 1
    print('\nChecagem de IDs e relacionamentos nos CSVs: OK.')
    print('AINDA NAO IMPORTE: falta avaliar duplicacoes economicas e validar com o banco PostgreSQL.')
    print('Nenhum XML, CSV ou tabela foi alterado.')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(validar())
    except (ValueError, OSError, csv.Error, UnicodeError) as exc:
        print('\nERRO:', exc)
        print('Nenhum arquivo ou tabela do PostgreSQL foi modificado.')
        sys.exit(1)
