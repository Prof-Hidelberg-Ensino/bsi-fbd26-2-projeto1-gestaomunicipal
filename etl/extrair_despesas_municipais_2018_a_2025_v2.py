#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""Extrai despesas municipais do TCE-PE, ano a ano, de 2018 a 2025.

COMO USAR (Windows, no CMD aberto na pasta ProjetoFBD):
  python "Despesas\Backup\TomeConta\Despesas\extrair_despesas_municipais_2018_a_2025.py"

Salvar ESTE script ao lado dos XMLs, em:
  ProjetoFBD/Despesas/Backup/TomeConta/Despesas/

GERA, PARA CADA ANO DISPONIVEL:
  despesas_municipais_ANO.csv
  fornecedores_despesas_novos_ANO.csv

- Os arquivos de origem e o PostgreSQL NAO SAO ALTERADOS.
- Pula anos sem XML, informando a ausencia; se 2025 nao estiver na pasta,
  nao gera o CSV de 2025. O programa NAO baixa XMLs da Internet.
- IDs de empenho que se repetem no MESMO ano com dados divergentes sao
  isolados integralmente em conflitos_despesas_ANO.csv; nenhuma de suas
  versoes entra no CSV principal ate revisao manual. IDs repetidos iguais
  permanecem apenas uma vez. Nenhum conflito e silenciosamente escolhido.
- Em 2022, usa SOMENTE SCA_Despesas_2022.xml, sem somar os 12 arquivos
  _2022_01 a _2022_12, para evitar duplicacao.
- Preserva os IDs dos fornecedores ja carregados e dos anos processados.
- Nao exporta id_despesa, porque o PostgreSQL gera essa chave (IDENTITY).
- Guarda ID_EMPENHO em id_empenho_origem; IDs podem reiniciar a cada ano.
- id_contrato fica vazio quando nao existe ligacao comprovada.
- O CPF/CNPJ passa por verificacao de FORMATO, nao de digitos verificadores.
- Nao importa CSVs no pgAdmin automaticamente. VERIFIQUE ANTES DE IMPORTAR.
- Confirme espaco livre no disco: XMLs e CSVs podem ser muito grandes.

Se ocorrer erro em um ano, a execucao para nesse ano sem apagar arquivos
validos de anos anteriores. Arquivos temporarios terminam em '.parcial'.
Se os dois CSVs de um ano ja existirem, esse ano e pulado e os fornecedores
novos dele sao incluidos no mapeamento para os anos seguintes.
"""
import csv
import io
import json
import re
import sqlite3
import sys
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from xml.etree import ElementTree as ET

BASE = Path(__file__).resolve().parents[4]
PASTA = BASE / 'Despesas' / 'Backup' / 'TomeConta' / 'Despesas'
UG = BASE / 'Informacoes_Basicas' / 'Backup' / 'TomeConta' / 'Informacoes_Basicas' / 'UG.xml'
CSVS_FORNECEDORES_BASE = [
    BASE / 'Fornecedores' / 'Backup' / 'TomeConta' / 'Fornecedores' / 'fornecedores.csv',
    BASE / 'Contratos' / 'Backup' / 'TomeConta' / 'Contratos' / 'fornecedores_contratos_novos.csv',
]
ANOS = range(2018, 2026)
MAX_NUMERICO = Decimal('9999999999999.99')
COLUNAS_D = [
    'data_empenho', 'numero_empenho', 'ano_referencia', 'valor_empenhado',
    'valor_pago', 'funcao', 'subfuncao', 'valor_liquido',
    'id_unidade_gestora', 'id_fornecedor', 'id_contrato', 'id_empenho_origem',
]
COLUNAS_F = ['id_fornecedor', 'cnpj_cpf', 'nome_razao_social']

REF_XML = re.compile(r'&#([xX][0-9a-fA-F]+|[0-9]+);')
CONTROLES = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]')
DECLARACAO = re.compile(r'^(?:\ufeff)?\s*<\?xml\b[^>]*\?>', re.I)
ENCODING_XML = re.compile(r'(\bencoding\s*=\s*)(["\'])(.*?)(\2)', re.I | re.S)


def codigo_xml_permitido(n):
    return n in (9, 10, 13) or 0x20 <= n <= 0xD7FF or 0xE000 <= n <= 0xFFFD or 0x10000 <= n <= 0x10FFFF


def detectar_codificacao(caminho):
    with caminho.open('rb') as f:
        b = f.read(512)
    if b.startswith((b'\xff\xfe', b'\xfe\xff')):
        return 'utf-16'
    if b.startswith(b'\xef\xbb\xbf'):
        return 'utf-8-sig'
    if b.startswith(b'<\x00?\x00'):
        return 'utf-16-le'
    if b.startswith(b'\x00<\x00?'):
        return 'utf-16-be'
    m = re.search(rb'\bencoding\s*=\s*[\'\"]([A-Za-z0-9._-]+)[\'\"]', b, re.I)
    return m.group(1).decode('ascii') if m else 'utf-8'


class LeitorXML:
    """Leitura incremental com substituicao de referencias XML proibidas."""
    def __init__(self, caminho):
        self.codificacao = detectar_codificacao(caminho)
        self.arquivo = caminho.open('rb')
        self.texto = io.TextIOWrapper(self.arquivo, encoding=self.codificacao, errors='strict')
        self.buffer = bytearray()
        self.pendente = ''
        self.inicio = True
        self.fim = False
        self.refs_corrigidas = 0
        self.controles_corrigidos = 0

    def limpar(self, s):
        def substituir(m):
            bruto = m.group(1)
            hexadecimal = bruto[0].lower() == 'x'
            numero = int(bruto[1:] if hexadecimal else bruto, 16 if hexadecimal else 10)
            if codigo_xml_permitido(numero):
                return m.group(0)
            self.refs_corrigidas += 1
            return ' '
        s = REF_XML.sub(substituir, s)
        self.controles_corrigidos += len(CONTROLES.findall(s))
        return CONTROLES.sub(' ', s)

    def read(self, tamanho=16384):
        if tamanho is None or tamanho < 0:
            tamanho = 65536
        if not tamanho:
            return b''
        while len(self.buffer) < tamanho and not self.fim:
            parte = self.texto.read(65536)
            if not parte:
                self.buffer.extend(self.limpar(self.pendente).encode('utf-8'))
                self.pendente = ''
                self.fim = True
                break
            texto = self.pendente + parte
            amp = texto.rfind('&')
            if amp >= 0 and ';' not in texto[amp:] and len(texto) - amp < 4096:
                self.pendente = texto[amp:]
                texto = texto[:amp]
            else:
                self.pendente = ''
            if self.inicio:
                self.inicio = False
                texto = texto.lstrip('\ufeff')
                m = DECLARACAO.match(texto)
                if m:
                    declarado = ENCODING_XML.sub(
                        lambda x: x.group(1) + x.group(2) + 'UTF-8' + x.group(2),
                        m.group(0))
                    texto = declarado + texto[m.end():]
            self.buffer.extend(self.limpar(texto).encode('utf-8'))
        resultado = bytes(self.buffer[:tamanho])
        del self.buffer[:tamanho]
        return resultado

    def close(self):
        self.texto.close()


def tag(s):
    return s.rsplit('}', 1)[-1]


def campos(elemento):
    return {tag(x.tag): (x.text or '').strip() for x in elemento if len(x) == 0}


def inteiro(s):
    if s and s.strip().isdecimal():
        i = int(s.strip())
        if 0 < i <= 2147483647:
            return i
    return None


def doc_valido(s):
    doc = re.sub(r'\D', '', str(s or ''))
    return doc if len(doc) in (11, 14) and len(set(doc)) > 1 else None


def valor_sql(s):
    if not s:
        return ''
    try:
        n = Decimal(s.replace(',', '.')).quantize(Decimal('0.01'))
        return str(n) if n.is_finite() and abs(n) <= MAX_NUMERICO else None
    except (InvalidOperation, ValueError):
        return None


def data_sql(s):
    if not s:
        return ''
    try:
        return date.fromisoformat(s[:10]).isoformat()
    except ValueError:
        return None


def carregar_ugs():
    if not UG.is_file():
        raise ValueError('Arquivo de unidades gestoras nao encontrado: ' + str(UG))
    ids = set()
    raiz = ET.parse(UG).getroot()
    for el in raiz:
        if tag(el.tag) != 'UG':
            continue
        d = campos(el)
        if d.get('ESFERA', '').upper() == 'MUNICIPAL' and d.get('UNIFED', '').upper() == 'PE':
            i = inteiro(d.get('ID_UNIDADE_GESTORA'))
            if i is not None:
                ids.add(i)
    return ids


def carregar_fornecedores(arquivo, docs, ids):
    if not arquivo.is_file():
        raise ValueError('CSV de fornecedores nao encontrado: ' + str(arquivo))
    quantidade = 0
    with arquivo.open('r', encoding='utf-8-sig', newline='') as f:
        rd = csv.DictReader(f)
        if not set(COLUNAS_F).issubset(rd.fieldnames or []):
            raise ValueError('Colunas de fornecedor ausentes em ' + str(arquivo))
        for row in rd:
            i, d = inteiro(row.get('id_fornecedor')), doc_valido(row.get('cnpj_cpf'))
            if i is None or d is None or i in ids or d in docs:
                raise ValueError('ID/documento duplicado ou invalido no CSV ' + str(arquivo))
            ids.add(i)
            docs[d] = i
            quantidade += 1
    return quantidade


def checar_csv_ano_existente(ano, arquivo_d, arquivo_f):
    if arquivo_d.exists() != arquivo_f.exists():
        raise ValueError(f'Ano {ano}: apenas um dos CSVs existe. Verifique antes de continuar, sem apagar arquivos.')
    if not arquivo_d.exists():
        return False
    with arquivo_d.open('r', encoding='utf-8-sig', newline='') as f:
        cabecalho = next(csv.reader(f), [])
        if cabecalho != COLUNAS_D:
            raise ValueError(f'CSV de despesas de {ano} tem colunas inesperadas: {arquivo_d}')
        if next(csv.reader(f), None) is None:
            raise ValueError(f'CSV de despesas de {ano} esta vazio: {arquivo_d}')
    return True


def extrair_ano(ano, xml, ugs, docs, ids):
    saida_d = PASTA / f'despesas_municipais_{ano}.csv'
    saida_f = PASTA / f'fornecedores_despesas_novos_{ano}.csv'
    temp_d = PASTA / f'despesas_municipais_{ano}.csv.parcial'
    temp_f = PASTA / f'fornecedores_despesas_novos_{ano}.csv.parcial'
    temp_db = PASTA / f'controle_ids_despesas_{ano}.sqlite.tmp'
    saida_a = PASTA / f'conflitos_despesas_{ano}.csv'
    temp_a = PASTA / f'conflitos_despesas_{ano}.csv.parcial'
    temp_filtrado = PASTA / f'despesas_municipais_{ano}.csv.filtrado.parcial'
    if any(p.exists() for p in (saida_d, saida_f, temp_d, temp_f, temp_db, saida_a, temp_a, temp_filtrado)):
        raise ValueError('Ja ha CSV/arquivo temporario para o ano ' + str(ano) + '. Verifique a pasta antes de prosseguir.')

    cont = Counter()
    leitor = None
    con = None
    sucesso = False
    novos_docs = {}
    proximo_id = max(ids) if ids else 0
    try:
        con = sqlite3.connect(temp_db)
        con.execute('PRAGMA journal_mode=OFF')
        con.execute('PRAGMA synchronous=OFF')
        con.execute('CREATE TABLE vistos (orig TEXT PRIMARY KEY, assinatura TEXT NOT NULL) WITHOUT ROWID')
        con.execute('CREATE TABLE conflitos (orig TEXT PRIMARY KEY) WITHOUT ROWID')
        con.execute('BEGIN')
        leitor = LeitorXML(xml)
        print(f'Codificacao detectada: {leitor.codificacao}', flush=True)
        with temp_d.open('w', encoding='utf-8-sig', newline='') as fd, temp_f.open('w', encoding='utf-8-sig', newline='') as ff:
            wd, wf = csv.writer(fd), csv.writer(ff)
            wd.writerow(COLUNAS_D)
            wf.writerow(COLUNAS_F)
            nivel = 0
            raiz = None
            for evento, elem in ET.iterparse(leitor, events=('start', 'end')):
                if evento == 'start':
                    nivel += 1
                    if nivel == 1:
                        raiz = elem
                    continue
                if nivel == 2 and tag(elem.tag) in (f'VW_SCA_Despesas_{ano}', 'VW_SCA_Despesas', 'SCA_Despesas'):
                    cont['registros_examinados'] += 1
                    d = campos(elem)
                    ugid = inteiro(d.get('ID_UNIDADE_GESTORA'))
                    if (d.get('ESFERA', '').upper() != 'M' or ugid not in ugs or
                            d.get('ANO_REFERENCIA', '') != str(ano)):
                        cont['fora_recorte'] += 1
                    else:
                        orig = d.get('ID_EMPENHO', '')
                        numero = d.get('NUMERO_EMPENHO', '')
                        funcao = d.get('FUNCAO', '')
                        subfuncao = d.get('SUBFUNCAO', '')
                        data = data_sql(d.get('DATA_EMPENHO', ''))
                        valores = [valor_sql(d.get(k, '')) for k in
                                   ('VALOR_EMPENHADO', 'VALOR_PAGO', 'VALOR_LIQUIDADO')]
                        if not orig or len(orig) > 50 or not orig.isdecimal():
                            cont['id_empenho_invalido'] += 1
                        elif len(numero) > 50 or len(funcao) > 100 or len(subfuncao) > 100:
                            cont['texto_longo'] += 1
                        elif data is None or any(v is None for v in valores):
                            cont['data_ou_valor_invalido'] += 1
                        else:
                            doc = doc_valido(d.get('CPF_CNPJ', ''))
                            nome = d.get('NOME_FORNECEDOR', '')
                            assinatura = json.dumps(
                                [numero, data, ugid, *valores, funcao, subfuncao, doc or '', nome],
                                ensure_ascii=False, separators=(',', ':'))
                            try:
                                con.execute('INSERT INTO vistos(orig, assinatura) VALUES (?, ?)', (orig, assinatura))
                            except sqlite3.IntegrityError:
                                anterior = con.execute('SELECT assinatura FROM vistos WHERE orig=?', (orig,)).fetchone()[0]
                                if anterior == assinatura:
                                    cont['empenhos_repetidos_iguais'] += 1
                                    # Este continue salta o fim do loop de eventos XML;
                                    # encerrar o elemento e ajustar nivel antes dele.
                                    # Sem isso, registros posteriores seriam ignorados!
                                    elem.clear()
                                    if raiz is not None:
                                        raiz.clear()
                                    nivel -= 1
                                    continue
                                else:
                                    cont['empenhos_repetidos_diferentes'] += 1
                                    con.execute('INSERT OR IGNORE INTO conflitos(orig) VALUES (?)', (orig,))
                                    # Preserva as duas versoes no CSV temporario.
                                    # No fim, TODAS as versoes desse ID vao para auditoria,
                                    # fora do CSV principal usado em analises.
                            idfor = ''
                            if doc:
                                if doc not in docs and doc not in novos_docs:
                                    if nome:
                                        proximo_id += 1
                                        novos_docs[doc] = proximo_id
                                        if len(nome) > 150:
                                            cont['nomes_fornecedor_truncados'] += 1
                                        wf.writerow([proximo_id, doc, nome[:150]])
                                        cont['fornecedores_novos'] += 1
                                    else:
                                        cont['fornecedor_sem_nome'] += 1
                                idfor = docs.get(doc, novos_docs.get(doc, ''))
                            else:
                                cont['documento_ausente_ou_invalido'] += 1
                            wd.writerow([data, numero, ano, *valores[:1], valores[1], funcao,
                                         subfuncao, valores[2], ugid, idfor, '', orig])
                            cont['despesas_exportadas'] += 1
                    if cont['registros_examinados'] % 100000 == 0:
                        con.commit()
                        con.execute('BEGIN')
                        print(f'  {ano}: examinados={cont["registros_examinados"]:,}, '
                              f'exportados={cont["despesas_exportadas"]:,}, '
                              f'fornecedores_novos={cont["fornecedores_novos"]:,}', flush=True)
                if nivel == 2:
                    elem.clear()
                    if raiz is not None:
                        raiz.clear()
                nivel -= 1
        con.commit()
        if not cont['registros_examinados']:
            raise ValueError(f'Nenhum registro XML reconhecido em {xml.name}; pode ser outra estrutura.')
        if not cont['despesas_exportadas']:
            raise ValueError(f'Ano {ano}: nenhuma despesa valida; arquivos nao liberados.')

        # Isolar TODAS as versoes de IDs divergentes sem escolher uma arbitrariamente.
        qtd_ids_conflitantes = con.execute('SELECT COUNT(*) FROM conflitos').fetchone()[0]
        if qtd_ids_conflitantes:
            print(f'ATENCAO: {qtd_ids_conflitantes} ID(s) com valores divergentes. '
                  'Separando todas as versoes em CSV de auditoria...', flush=True)
            auditados = 0
            restantes = 0
            with temp_d.open('r', encoding='utf-8-sig', newline='') as fi, \
                    temp_filtrado.open('w', encoding='utf-8-sig', newline='') as fo, \
                    temp_a.open('w', encoding='utf-8-sig', newline='') as fa:
                reader = csv.DictReader(fi)
                if reader.fieldnames != COLUNAS_D:
                    raise ValueError('Cabecalho interno de despesas inesperado')
                writer_final = csv.DictWriter(fo, fieldnames=COLUNAS_D)
                writer_auditoria = csv.DictWriter(fa, fieldnames=COLUNAS_D)
                writer_final.writeheader()
                writer_auditoria.writeheader()
                for row in reader:
                    chave = row['id_empenho_origem']
                    if con.execute('SELECT 1 FROM conflitos WHERE orig=?', (chave,)).fetchone():
                        writer_auditoria.writerow(row)
                        auditados += 1
                    else:
                        writer_final.writerow(row)
                        restantes += 1
            temp_filtrado.replace(temp_d)
            cont['despesas_isoladas_por_conflito'] = auditados
            cont['despesas_exportadas'] = restantes
        if not cont['despesas_exportadas']:
            raise ValueError(f'Ano {ano}: apenas despesas conflitantes; CSV principal nao liberado.')

        print(f'\nRESUMO {ano}:')
        for nome in ('registros_examinados', 'fora_recorte', 'despesas_exportadas',
                     'fornecedores_novos', 'documento_ausente_ou_invalido', 'fornecedor_sem_nome',
                     'id_empenho_invalido', 'texto_longo', 'data_ou_valor_invalido',
                     'empenhos_repetidos_iguais', 'empenhos_repetidos_diferentes',
                     'despesas_isoladas_por_conflito', 'nomes_fornecedor_truncados'):
            print(f'  {nome}: {cont[nome]}')
        print(f'  ids_distintos_com_conflitos: {qtd_ids_conflitantes}')
        print(f'  referencias_xml_corrigidas: {leitor.refs_corrigidas}')
        print(f'  caracteres_controle_corrigidos: {leitor.controles_corrigidos}')
        # So disponibilizar CSVs completos depois do XML todo ser lido sem erros.
        # Nao altera nem apaga o XML de origem.
        if qtd_ids_conflitantes:
            temp_a.replace(saida_a)
        temp_d.replace(saida_d)
        temp_f.replace(saida_f)
        sucesso = True
        docs.update(novos_docs)
        ids.update(novos_docs.values())
        print('\n  CSV DESPESAS:', saida_d)
        print('  CSV NOVOS FORNECEDORES:', saida_f)
        if qtd_ids_conflitantes:
            print('  CSV DE CONFLITOS (NAO IMPORTAR):', saida_a)
            print('  ATENCAO: revisar as despesas isoladas antes de considerar o ano completo.')
        print('  NAO IMPORTE OS CSVs NO PGADMIN sem conferir todos os resumos.', flush=True)
        return cont['despesas_exportadas']
    finally:
        if leitor is not None:
            leitor.close()
        if con is not None:
            con.close()
        if temp_db.exists():
            temp_db.unlink()
        if not sucesso:
            # CSVs temporarios podem ser gerados parcialmente em caso de erro.
            for p in (temp_d, temp_f, temp_a, temp_filtrado):
                if p.exists():
                    p.unlink()


def executar():
    for p in CSVS_FORNECEDORES_BASE:
        if not p.is_file():
            raise ValueError('Arquivo essencial nao encontrado: ' + str(p))
    ugs = carregar_ugs()
    docs, ids = {}, set()
    for p in CSVS_FORNECEDORES_BASE:
        carregar_fornecedores(p, docs, ids)
    print('UGs municipais de PE:', len(ugs))
    print('Fornecedores ja cadastrados na base:', len(docs))
    print('XMLs originais e PostgreSQL serao preservados.\n')

    concluidos, ignorados, faltantes = [], [], []
    for ano in ANOS:
        xml = PASTA / f'SCA_Despesas_{ano}.xml'
        saida_d = PASTA / f'despesas_municipais_{ano}.csv'
        saida_f = PASTA / f'fornecedores_despesas_novos_{ano}.csv'
        print('\n' + '=' * 55)
        print('ANO', ano, flush=True)
        print('=' * 55)
        if checar_csv_ano_existente(ano, saida_d, saida_f):
            qtd = carregar_fornecedores(saida_f, docs, ids)
            print(f'CSV de {ano} ja existe: nao sobrescrevo nem processo novamente.')
            print(f'Fornecedores do ano carregados para proximas etapas: {qtd}')
            ignorados.append(ano)
            continue
        if not xml.is_file():
            print('ATENCAO: XML nao encontrado:', xml.name)
            print('Nao e possivel produzir o CSV desse ano sem baixar o XML original.')
            faltantes.append(ano)
            # Continuar permite processar os anos presentes, mantendo IDs de fornecedores unicos.
            continue
        print('XML:', xml.name, f'({xml.stat().st_size / 1024**2:.1f} MB)')
        if ano == 2022 and any(PASTA.glob('SCA_Despesas_2022_??.xml')):
            print('AVISO: arquivos mensais de 2022 encontrados. Vou usar somente o anual, sem somar os mensais.')
        extrair_ano(ano, xml, ugs, docs, ids)
        concluidos.append(ano)

    print('\n' + '=' * 55)
    print('RELATORIO FINAL')
    print('CSVs novos criados para os anos:', concluidos or '(nenhum)')
    print('Anos com CSV ja existente (preservados):', ignorados or '(nenhum)')
    print('Anos sem arquivo XML:', faltantes or '(nenhum)')
    print('Fornecedores reconhecidos na soma dos CSVs:', len(docs))
    print('NAO IMPORTE OS CSVs AINDA. Confira os resumos e eventuais conflitos, ano por ano.')
    if faltantes:
        print('ATENCAO: a extração NAO esta completa para 2018-2025.')


if __name__ == '__main__':
    try:
        executar()
    except (OSError, ValueError, UnicodeError, ET.ParseError, sqlite3.Error) as exc:
        print('\nERRO:', exc)
        print('A execucao parou sem alterar o PostgreSQL. CSVs completos anteriores foram preservados.')
        sys.exit(1)
