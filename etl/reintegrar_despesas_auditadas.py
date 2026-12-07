#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reintegra despesas separadas apenas por repeticao do ID_EMPENHO global.

Uso (CMD aberto em C:\\Users\\diogo\\Downloads\\ProjetoFBD):
  python "Despesas\\Backup\\TomeConta\\Despesas\\reintegrar_despesas_auditadas.py"

Coloque este script na mesma pasta dos arquivos despesas_municipais_ANO.csv e
conflitos_despesas_ANO.csv. Nao modifica os CSVs originais nem o PostgreSQL.

Valida que cada combinacao (ano_referencia, id_unidade_gestora,
id_empenho_origem) aparece no maximo uma vez na uniao. Se ocorrer conflito,
interrompe aquele ano sem publicar o resultado. Gera arquivos *_reconciliadas.csv
para 2018, 2019, 2021 e 2022. Antes de importar, confira os totais e a
integridade referencial dos fornecedores.

IMPORTANTE: chave composta unica NAO prova que nao ha duplicatas economicas
representadas por chaves diferentes. O resultado ainda precisa de auditoria.
"""
import csv
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ANOS = (2018, 2019, 2021, 2022)
CHAVE = ('ano_referencia', 'id_unidade_gestora', 'id_empenho_origem')
COLUNAS_MINIMAS = set(CHAVE) | {
    'data_empenho', 'numero_empenho', 'valor_empenhado', 'valor_pago',
    'valor_liquido', 'funcao', 'subfuncao', 'id_fornecedor', 'id_contrato'
}


def combinar_ano(ano):
    principal = PASTA / f'despesas_municipais_{ano}.csv'
    auditoria = PASTA / f'conflitos_despesas_{ano}.csv'
    destino = PASTA / f'despesas_municipais_{ano}_reconciliadas.csv'
    parcial = PASTA / f'despesas_municipais_{ano}_reconciliadas.csv.parcial'
    for arq in (principal, auditoria):
        if not arq.is_file():
            raise ValueError(f'Arquivo ausente: {arq.name}')
    if destino.exists() or parcial.exists():
        raise ValueError(f'Arquivo de destino ja existe: {destino.name} (ou .parcial). Nao sobrescrevi nada.')

    fd_db, nome_db = tempfile.mkstemp(prefix=f'checa_despesa_{ano}_', suffix='.sqlite')
    os.close(fd_db)
    cont_principal = cont_auditoria = 0
    try:
        with sqlite3.connect(nome_db) as con:
            con.execute('PRAGMA journal_mode=OFF')
            con.execute('PRAGMA synchronous=OFF')
            con.execute('CREATE TABLE chaves (ano TEXT NOT NULL, ug TEXT NOT NULL, empenho TEXT NOT NULL, PRIMARY KEY (ano, ug, empenho)) WITHOUT ROWID')
            with principal.open('r', encoding='utf-8-sig', newline='') as fp, \
                 auditoria.open('r', encoding='utf-8-sig', newline='') as fa, \
                 parcial.open('w', encoding='utf-8-sig', newline='') as fo:
                rp, ra = csv.DictReader(fp), csv.DictReader(fa)
                colp, cola = rp.fieldnames, ra.fieldnames
                if not colp or not cola or colp != cola:
                    raise ValueError(f'Ano {ano}: colunas diferentes entre os arquivos; nenhum arquivo final gerado.')
                if not COLUNAS_MINIMAS.issubset(colp):
                    raise ValueError(f'Ano {ano}: campos obrigatorios ausentes no CSV.')
                writer = csv.DictWriter(fo, fieldnames=colp)
                writer.writeheader()
                for origem, reader in (('principal', rp), ('auditoria', ra)):
                    for n, linha in enumerate(reader, start=2):
                        chave = tuple((linha.get(c) or '').strip() for c in CHAVE)
                        if not all(chave) or chave[0] != str(ano):
                            raise ValueError(f'Ano {ano}, arquivo {origem}, linha {n}: chave incompleta ou ano incorreto.')
                        try:
                            con.execute('INSERT INTO chaves(ano, ug, empenho) VALUES (?, ?, ?)', chave)
                        except sqlite3.IntegrityError as exc:
                            raise ValueError(f'Ano {ano}, arquivo {origem}, linha {n}: chave repetida {chave}. Nao importei nem corrigi silenciosamente.') from exc
                        writer.writerow(linha)
                        if origem == 'principal':
                            cont_principal += 1
                        else:
                            cont_auditoria += 1
                        total = cont_principal + cont_auditoria
                        if total % 250000 == 0:
                            con.commit()
                            print(f'  {ano}: {total:,} linhas verificadas...', flush=True)
                con.commit()
        parcial.replace(destino)
        print(f'ANO {ano}: principal={cont_principal:,}; auditoria={cont_auditoria:,}; total={cont_principal + cont_auditoria:,}')
        print(f'  GERADO: {destino.name}')
        return cont_principal, cont_auditoria
    finally:
        try:
            os.remove(nome_db)
        except OSError:
            pass
        if parcial.exists():
            parcial.unlink()


def main():
    print('PASTA:', PASTA)
    print('Este script NAO altera XMLs, CSVs existentes nem o PostgreSQL.')
    print('Compara a chave (ano_referencia, id_unidade_gestora, id_empenho_origem).')
    print('Os arquivos gerados ainda precisarao ser validados antes de importar.\n')
    soma = 0
    for ano in ANOS:
        a, b = combinar_ano(ano)
        soma += b
    print(f'\nFIM: {soma:,} registros de auditoria adicionados a NOVAS copias dos CSVs.')
    print('NAO IMPORTE AINDA. Precisamos conferir fornecedores e ausencia de duplicacoes economicas.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, sqlite3.Error, csv.Error) as e:
        print('ERRO:', e)
        print('Nenhum CSV original ou tabela do PostgreSQL foi alterado.')
        sys.exit(1)
