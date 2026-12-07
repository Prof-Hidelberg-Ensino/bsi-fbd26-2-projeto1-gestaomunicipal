"""Verifica chaves compostas de despesas sem alterar os arquivos CSV ou PostgreSQL.

Coloque este script em ProjetoFBD/Despesas/Backup/TomeConta/Despesas
junto aos CSVs despesas_municipais_YYYY.csv e conflitos_despesas_YYYY.csv.
"""

import csv
import os
import sqlite3
import tempfile
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ANOS = (2018, 2019, 2021, 2022)
CAMPOS = ('ano_referencia', 'id_unidade_gestora', 'id_empenho_origem')
TAM_LOTE = 10_000


def chave(registro):
    valores = [str(registro.get(campo, '') or '').strip() for campo in CAMPOS]
    if not all(valores):
        return None
    return '\x1f'.join(valores)


def ler_csv(caminho):
    with caminho.open('r', encoding='utf-8-sig', newline='') as arquivo:
        leitor = csv.DictReader(arquivo)
        faltando = [campo for campo in CAMPOS if campo not in (leitor.fieldnames or [])]
        if faltando:
            raise ValueError(f'Colunas ausentes em {caminho.name}: {faltando}')
        yield from leitor


def verificar_ano(ano):
    principal = PASTA / f'despesas_municipais_{ano}.csv'
    auditoria = PASTA / f'conflitos_despesas_{ano}.csv'
    if not principal.is_file() or not auditoria.is_file():
        print(f'ANO {ano}: arquivos ausentes: ' + ', '.join(p.name for p in (principal, auditoria) if not p.is_file()))
        return False

    fd, banco_temporario = tempfile.mkstemp(prefix=f'confere_despesas_{ano}_', suffix='.sqlite3')
    os.close(fd)
    try:
        with sqlite3.connect(banco_temporario) as con:
            con.execute('PRAGMA journal_mode=OFF')
            con.execute('PRAGMA synchronous=OFF')
            con.execute('CREATE TABLE chaves (chave TEXT PRIMARY KEY) WITHOUT ROWID')
            total_principal = duplicadas_principal = invalidas_principal = 0
            lote = []
            for linha in ler_csv(principal):
                total_principal += 1
                k = chave(linha)
                if k is None:
                    invalidas_principal += 1
                    continue
                lote.append((k,))
                if len(lote) >= TAM_LOTE:
                    antes = con.total_changes
                    con.executemany('INSERT OR IGNORE INTO chaves(chave) VALUES (?)', lote)
                    duplicadas_principal += len(lote) - (con.total_changes - antes)
                    lote.clear()
            if lote:
                antes = con.total_changes
                con.executemany('INSERT OR IGNORE INTO chaves(chave) VALUES (?)', lote)
                duplicadas_principal += len(lote) - (con.total_changes - antes)
            con.commit()

            total_auditoria = sobreposicoes = invalidas_auditoria = repetidas_auditoria = 0
            chaves_auditoria = set()
            for linha in ler_csv(auditoria):
                total_auditoria += 1
                k = chave(linha)
                if k is None:
                    invalidas_auditoria += 1
                    continue
                if k in chaves_auditoria:
                    repetidas_auditoria += 1
                chaves_auditoria.add(k)
                if con.execute('SELECT 1 FROM chaves WHERE chave=?', (k,)).fetchone():
                    sobreposicoes += 1

            print(f'\nANO {ano}')
            print(f'  CSV principal: {total_principal:,} linhas')
            print(f'  Chaves repetidas no principal: {duplicadas_principal:,}')
            print(f'  CSV auditoria: {total_auditoria:,} linhas')
            print(f'  Chaves repetidas na auditoria: {repetidas_auditoria:,}')
            print(f'  Sobreposicoes auditoria x principal: {sobreposicoes:,}')
            print(f'  Chaves incompletas (principal/auditoria): {invalidas_principal:,}/{invalidas_auditoria:,}')
            ok = not any((duplicadas_principal, repetidas_auditoria, sobreposicoes,
                          invalidas_principal, invalidas_auditoria))
            print('  RESULTADO: ' + ('SEM SOBREPOSICOES DETECTADAS' if ok else 'PRECISA DE REVISAO'))
            return ok
    finally:
        try:
            os.unlink(banco_temporario)
        except OSError:
            pass


def main():
    print('Conferindo CSVs da pasta:', PASTA)
    print('A verificacao usa banco SQLite temporario e nao modifica os CSVs nem o PostgreSQL.')
    resultados = [verificar_ano(ano) for ano in ANOS]
    print('\nRESULTADO GERAL:', 'QUATRO ANOS SEM SOBREPOSICOES' if all(resultados) else 'HA ITENS PARA REVISAR')
    print('NAO IMPORTE NENHUM CSV AINDA: essa etapa verifica apenas as chaves.')


if __name__ == '__main__':
    main()
