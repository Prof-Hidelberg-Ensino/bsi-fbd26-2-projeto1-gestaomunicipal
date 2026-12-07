#!/usr/bin/env python3
r"""Prepara CSVs de fornecedores NOVOS e contratos municipais do TCE-PE.

Execute no CMD aberto dentro da pasta ProjetoFBD:
    python "Contratos\Backup\TomeConta\Contratos\extrair_contratos_municipais_2018_2025.py"

ENTRADAS (arquivos ORIGINAIS não alterados):
    Contratos/Backup/TomeConta/Contratos/SCA_Contratos.xml
    Informacoes_Basicas/Backup/TomeConta/Informacoes_Basicas/UG.xml
    Fornecedores/Backup/TomeConta/Fornecedores/fornecedores.csv
    Licitacoes/Backup/TomeConta/Licitacoes/licitacoes_municipais_2018.csv ... 2025.csv

SAIDAS (não importa nada no PostgreSQL):
    Contratos/Backup/TomeConta/Contratos/fornecedores_contratos_novos.csv
    Contratos/Backup/TomeConta/Contratos/contratos_municipais_2018_2025.csv

Ordem para importar no pgAdmin: NOVOS fornecedores primeiro; contratos em seguida.
Nunca importa o CSV antigo de 500 fornecedores novamente.

Cuidados: não inventa fornecedor 'NAO INFORMADO'; pula contratos sem documento
válido e reporta quantos. Não confunde DataInicioVigencia com data_assinatura.
Qualquer divergência entre registros do mesmo CodigoContrato bloqueia as saídas.
"""

import csv
import io
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from xml.etree import ElementTree as ET

MIN_ANO, MAX_ANO = 2018, 2025
INT_MAX = 2_147_483_647
MAX_NOME_FORNECEDOR = 150
MAX_NUMERO_CONTRATO = 50
NUMERIC_MAX = Decimal('9999999999999.99')  # NUMERIC(15,2)

# Leitura segura de XMLs que podem estar em UTF-16 e conter referências ilegais.
REF_NUMERICA = re.compile(r'&#([xX][0-9a-fA-F]+|[0-9]+);')
CONTROLE_XML = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]')
DECLARACAO_XML = re.compile(r'^(?:\ufeff)?\s*<\?xml\b[^>]*\?>', re.I)
ATRIBUTO_ENCODING = re.compile(r'(\bencoding\s*=\s*)(["\'])(.*?)(\2)', re.I | re.S)


def codigo_valido(n):
    return n in (9, 10, 13) or 0x20 <= n <= 0xD7FF or 0xE000 <= n <= 0xFFFD or 0x10000 <= n <= 0x10FFFF


def detectar_codificacao(caminho):
    with caminho.open('rb') as arq:
        b = arq.read(512)
    if b.startswith((b'\xff\xfe', b'\xfe\xff')):
        return 'utf-16'
    if b.startswith(b'\xef\xbb\xbf'):
        return 'utf-8-sig'
    if b.startswith(b'<\x00?\x00'):
        return 'utf-16-le'
    if b.startswith(b'\x00<\x00?'):
        return 'utf-16-be'
    m = re.search(rb'\bencoding\s*=\s*[\'"]([A-Za-z0-9._-]+)[\'"]', b[:512], re.I)
    return m.group(1).decode('ascii') if m else 'utf-8'


class LeitorXmlSeguro:
    def __init__(self, caminho):
        self.codificacao = detectar_codificacao(caminho)
        self.f = caminho.open('rb')
        self.texto = io.TextIOWrapper(self.f, encoding=self.codificacao, errors='strict', newline=None)
        self.buffer = bytearray()
        self.pendente = ''
        self.fim = False
        self.inicio = True
        self.refs_corrigidas = 0
        self.controles_corrigidos = 0

    def _limpar(self, texto):
        def ref_sub(m):
            x = m.group(1)
            base = 16 if x[:1] in ('x', 'X') else 10
            numero = int(x[1:] if base == 16 else x, base)
            if codigo_valido(numero):
                return m.group(0)
            self.refs_corrigidas += 1
            return ' '
        texto = REF_NUMERICA.sub(ref_sub, texto)
        self.controles_corrigidos += len(CONTROLE_XML.findall(texto))
        return CONTROLE_XML.sub(' ', texto)

    def read(self, size=16384):
        if size is None or size < 0:
            size = 65536
        if size == 0:
            return b''
        while len(self.buffer) < size and not self.fim:
            chunk = self.texto.read(65536)
            if not chunk:
                if self.pendente:
                    self.buffer.extend(self._limpar(self.pendente).encode('utf-8'))
                    self.pendente = ''
                self.fim = True
                break
            bloco = self.pendente + chunk
            amp = bloco.rfind('&')
            if amp != -1 and ';' not in bloco[amp:] and len(bloco) - amp < 4096:
                self.pendente = bloco[amp:]
                bloco = bloco[:amp]
            else:
                self.pendente = ''
            if self.inicio:
                self.inicio = False
                bloco = bloco.lstrip('\ufeff')
                m = DECLARACAO_XML.match(bloco)
                if m:
                    original = m.group(0)
                    novo = ATRIBUTO_ENCODING.sub(lambda x: x.group(1) + x.group(2) + 'UTF-8' + x.group(2), original)
                    bloco = novo + bloco[m.end():]
            self.buffer.extend(self._limpar(bloco).encode('utf-8'))
        resp = bytes(self.buffer[:size])
        del self.buffer[:size]
        return resp

    def close(self):
        self.texto.close()


def tag(s):
    return s.rsplit('}', 1)[-1]


def dados(elem):
    return {tag(ch.tag): (ch.text or '').strip() for ch in elem if len(ch) == 0}


def inteiro(s, obrigatorio=True):
    s = str(s or '').strip()
    if not s:
        return None
    if not s.isdecimal():
        return None
    n = int(s)
    return n if 0 < n <= INT_MAX else None


def documento(s):
    digitos = re.sub(r'\D', '', str(s or ''))
    if len(digitos) not in (11, 14) or len(set(digitos)) == 1:
        return None
    return digitos


def moeda(s):
    s = (s or '').strip()
    if not s:
        return ''
    # Dados do XML geralmente usam ponto como separador decimal.
    s = s.replace(',', '.')
    try:
        valor = Decimal(s).quantize(Decimal('.01'))
        if not valor.is_finite() or abs(valor) > NUMERIC_MAX:
            return None
        return str(valor)
    except (InvalidOperation, ValueError):
        return None


def ler_ugs(caminho):
    ids = set()
    raiz = ET.parse(caminho).getroot()
    for el in raiz:
        if tag(el.tag) != 'UG':
            continue
        d = dados(el)
        if d.get('ESFERA', '').casefold() != 'municipal' or d.get('UNIFED', '').upper() != 'PE':
            continue
        n = inteiro(d.get('ID_UNIDADE_GESTORA'))
        if n is not None:
            ids.add(n)
    return ids


def ler_licitacoes(pasta):
    ids = set()
    for ano in range(MIN_ANO, MAX_ANO + 1):
        arquivo = pasta / f'licitacoes_municipais_{ano}.csv'
        if not arquivo.is_file():
            raise ValueError(f'CSV de licitacoes ausente: {arquivo}')
        with arquivo.open('r', encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or 'id_licitacao' not in reader.fieldnames:
                raise ValueError(f'Falta coluna id_licitacao em {arquivo.name}')
            for row in reader:
                n = inteiro(row.get('id_licitacao'))
                if n is None or n in ids:
                    raise ValueError(f'ID vazio/invalido ou duplicado em {arquivo.name}: {row.get("id_licitacao")!r}')
                ids.add(n)
    return ids


def ler_fornecedores_existentes(arquivo):
    ids = {}
    valores_ids = set()
    with arquivo.open('r', encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        esperados = {'id_fornecedor', 'cnpj_cpf', 'nome_razao_social'}
        if not reader.fieldnames or not esperados.issubset(reader.fieldnames):
            raise ValueError(f'CSV de fornecedores nao tem {sorted(esperados)}: {arquivo}')
        for row in reader:
            n = inteiro(row.get('id_fornecedor'))
            doc = documento(row.get('cnpj_cpf'))
            if n is None or doc is None or n in valores_ids or doc in ids:
                raise ValueError('IDs/documentos invalidos ou repetidos no CSV de fornecedores existentes. Revisar antes de continuar.')
            ids[doc] = n
            valores_ids.add(n)
    if not ids:
        raise ValueError('CSV de fornecedores existentes vazio.')
    return ids, max(valores_ids)


def main():
    # CMD precisa estar na pasta ProjetoFBD.
    raiz = Path.cwd()
    pasta = raiz / 'Contratos' / 'Backup' / 'TomeConta' / 'Contratos'
    xml = pasta / 'SCA_Contratos.xml'
    ug = raiz / 'Informacoes_Basicas' / 'Backup' / 'TomeConta' / 'Informacoes_Basicas' / 'UG.xml'
    fornecedor_csv = raiz / 'Fornecedores' / 'Backup' / 'TomeConta' / 'Fornecedores' / 'fornecedores.csv'
    lic_dir = raiz / 'Licitacoes' / 'Backup' / 'TomeConta' / 'Licitacoes'
    saida_f = pasta / 'fornecedores_contratos_novos.csv'
    saida_c = pasta / 'contratos_municipais_2018_2025.csv'
    tmp_f = pasta / 'fornecedores_contratos_novos.csv.parcial'
    tmp_c = pasta / 'contratos_municipais_2018_2025.csv.parcial'

    for p in (xml, ug, fornecedor_csv):
        if not p.is_file():
            raise ValueError(f'Arquivo nao encontrado: {p}')
    for p in (saida_f, saida_c):
        if p.exists():
            raise ValueError(f'{p.name} ja existe. Nao vou sobrescrever resultados anteriores.')

    print('Conferindo unidades gestoras, licitacoes e fornecedores ja importados...')
    ids_ug = ler_ugs(ug)
    ids_lic = ler_licitacoes(lic_dir)
    fornecedores, prox_id = ler_fornecedores_existentes(fornecedor_csv)
    print(f'UGs municipais: {len(ids_ug)}; licitacoes nos CSVs: {len(ids_lic)}; fornecedores existentes: {len(fornecedores)}')
    print(f'Iniciando leitura de {xml.name} ({xml.stat().st_size / 1024 ** 2:.1f} MB)...')

    cont = {k: 0 for k in ('examinados', 'fora_do_periodo', 'fora_do_recorte', 'sem_id', 'sem_numero', 'numero_longo', 'valor_invalido', 'sem_documento', 'repetidos', 'divergentes', 'gerados', 'sem_licitacao_correspondente', 'nome_truncado')}
    vistos = {}  # ID de contrato -> tupla de valores: bloqueia divergencia no mesmo ID.
    reader = LeitorXmlSeguro(xml)
    try:
        with tmp_f.open('w', encoding='utf-8-sig', newline='') as ff, tmp_c.open('w', encoding='utf-8-sig', newline='') as fc:
            wf, wc = csv.writer(ff), csv.writer(fc)
            wf.writerow(['id_fornecedor', 'cnpj_cpf', 'nome_razao_social'])
            wc.writerow(['id_contrato', 'numero_contrato', 'data_assinatura', 'valor_contrato',
                         'id_unidade_gestora', 'id_fornecedor', 'id_licitacao'])
            raiz_xml = None
            nivel = 0
            for evento, elem in ET.iterparse(reader, events=('start', 'end')):
                if evento == 'start':
                    nivel += 1
                    if nivel == 1:
                        raiz_xml = elem
                    continue
                if nivel == 2 and tag(elem.tag) == 'SCA_Contrato':
                    cont['examinados'] += 1
                    d = dados(elem)
                    ano = inteiro(d.get('AnoContrato'))
                    ugid = inteiro(d.get('CodigoUJ'))
                    esfera = d.get('Esfera', '').strip().upper()
                    if ano is None or not MIN_ANO <= ano <= MAX_ANO:
                        cont['fora_do_periodo'] += 1
                    elif ugid not in ids_ug or (esfera and esfera not in ('M', 'MUNICIPAL')):
                        cont['fora_do_recorte'] += 1
                    else:
                        cid = inteiro(d.get('CodigoContrato'))
                        numero = d.get('NumeroContrato', '').strip()
                        valor = moeda(d.get('ValorContrato'))
                        doc = documento(d.get('CPFCNPJContratado'))
                        if cid is None:
                            cont['sem_id'] += 1
                        elif not numero:
                            cont['sem_numero'] += 1
                        elif len(numero) > MAX_NUMERO_CONTRATO:
                            cont['numero_longo'] += 1
                        elif valor is None:
                            cont['valor_invalido'] += 1
                        elif doc is None:
                            cont['sem_documento'] += 1
                        else:
                            pl = inteiro(d.get('CodigoPL'))
                            pl = pl if pl in ids_lic else None
                            if pl is None and d.get('CodigoPL', '').strip():
                                cont['sem_licitacao_correspondente'] += 1
                            # data_assinatura em branco: nao confundir com DataInicioVigencia.
                            sig = (numero, valor, ugid, doc, pl)
                            if cid in vistos:
                                if vistos[cid] == sig:
                                    cont['repetidos'] += 1
                                else:
                                    cont['divergentes'] += 1
                            else:
                                vistos[cid] = sig
                                if doc not in fornecedores:
                                    prox_id += 1
                                    nome = d.get('NomeContratado', '').strip() or 'NOME NAO INFORMADO NA ORIGEM'
                                    if len(nome) > MAX_NOME_FORNECEDOR:
                                        cont['nome_truncado'] += 1
                                        nome = nome[:MAX_NOME_FORNECEDOR]
                                    fornecedores[doc] = prox_id
                                    wf.writerow([prox_id, doc, nome])
                                wc.writerow([cid, numero, '', valor, ugid, fornecedores[doc], pl if pl is not None else ''])
                                cont['gerados'] += 1
                    elem.clear()
                    if raiz_xml is not None:
                        raiz_xml.clear()
                nivel -= 1
        print('\nRESUMO:')
        for chave, valor in cont.items():
            print(f'  {chave}: {valor}')
        print(f'  referencias_xml_corrigidas: {reader.refs_corrigidas}')
        print(f'  caracteres_controle_corrigidos: {reader.controles_corrigidos}')
        if not cont['gerados'] or cont['divergentes']:
            raise ValueError('Foram encontrados contratos divergentes com o mesmo ID, ou nenhum contrato valido. Saidas bloqueadas.')
        tmp_f.replace(saida_f)
        tmp_c.replace(saida_c)
        print(f'\nCSV de NOVOS fornecedores: {saida_f}')
        print(f'CSV de contratos municipais: {saida_c}')
        print('NAO IMPORTE OS ARQUIVOS AINDA: confira contagens e avisos primeiro.')
    finally:
        reader.close()
        for tmp in (tmp_f, tmp_c):
            if tmp.exists():
                tmp.unlink()


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, ET.ParseError, UnicodeError) as exc:
        print(f'\nERRO: {exc}')
        sys.exit(1)
