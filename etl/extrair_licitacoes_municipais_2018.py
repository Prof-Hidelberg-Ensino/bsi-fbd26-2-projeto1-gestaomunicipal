r"""Extrai licitacoes MUNICIPAIS de PE do XML SCA_LicitacoesDetalhes_2018.

Uso (a partir da pasta ProjetoFBD no CMD):
  python "Licitacoes\Backup\TomeConta\Licitacoes\extrair_licitacoes_municipais_2018.py" ^
    "Licitacoes\Backup\TomeConta\Licitacoes\SCA_LicitacoesDetalhes_2018.xml" ^
    "Informacoes_Basicas\Backup\TomeConta\Informacoes_Basicas\UG.xml"

Nao modifica o XML nem o PostgreSQL. Cria licitacoes_municipais_2018.csv
na mesma pasta do XML de licitacoes. Usa a lista de UGs municipais do
arquivo original UG.xml (1496 IDs no arquivo analisado para este projeto).
"""
import csv
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

COLUNAS = (
    'id_licitacao', 'codigo_processo', 'modalidade', 'ano',
    'situacao', 'id_unidade_gestora'
)


def nome_tag(tag):
    return tag.rsplit('}', 1)[-1]


def campos_xml(elemento):
    return {nome_tag(f.tag): (f.text or '').strip() for f in elemento if len(f) == 0}


def unidades_municipais(arquivo_ug):
    # O XML e pequeno; cada UG e classificada conforme ESFERA e UNIFED.
    raiz = ET.parse(arquivo_ug).getroot()
    ids = set()
    for elem in raiz.iter():
        if nome_tag(elem.tag) != 'UG' or not list(elem):
            continue
        d = campos_xml(elem)
        if d.get('ESFERA', '').strip().casefold() != 'municipal':
            continue
        if d.get('UNIFED', '').strip().upper() != 'PE':
            continue
        valor = d.get('ID_UNIDADE_GESTORA', '')
        if valor.isdecimal():
            ids.add(int(valor))
    return ids


def extrair(arquivo_licitacao, arquivo_ug):
    if not arquivo_licitacao.is_file():
        print(f'ERRO: XML de licitacoes nao encontrado: {arquivo_licitacao}')
        return 1
    if not arquivo_ug.is_file():
        print(f'ERRO: UG.xml nao encontrado: {arquivo_ug}')
        return 1

    ids_ug = unidades_municipais(arquivo_ug)
    if not ids_ug:
        print('ERRO: nao encontrei unidades gestoras municipais de PE no UG.xml.')
        return 2
    print(f'Unidades gestoras municipais de PE identificadas: {len(ids_ug)}', flush=True)
    print(f'Lendo XML: {arquivo_licitacao.name}', flush=True)

    # Uma linha do XML pode corresponder a um licitante, nao a uma
    # licitacao unica. Consolidamos por codigoPL ANTES de gerar o CSV.
    licitacoes = {}
    contabiliza = {'registros_xml': 0, 'ug_fora_recorte': 0,
                   'campos_ausentes_ou_invalidos': 0, 'repetidos': 0,
                   'metadados_diferentes': 0, 'ano_fora_recorte': 0}
    exemplos_conflito = []

    try:
        contexto = ET.iterparse(arquivo_licitacao, events=('start', 'end'))
        _, raiz = next(contexto)
        for evento, elem in contexto:
            if evento != 'end' or nome_tag(elem.tag) != 'VW_SCA_LicitacoesDetalhes_2018':
                continue
            contabiliza['registros_xml'] += 1
            d = campos_xml(elem)
            # Limpa elementos ja processados para nao ocupar centenas de MB.
            elem.clear()
            raiz.clear()

            ug_txt = d.get('codigoUG', '')
            codigo = d.get('codigoPL', '')
            processo = d.get('NumeroProcesso', '').strip()
            ano_txt = (d.get('AnoModalidade') or d.get('AnoProcesso') or '').strip()
            if not ug_txt.isdecimal() or int(ug_txt) not in ids_ug:
                contabiliza['ug_fora_recorte'] += 1
                continue
            modalidade = d.get('NomeModalidade', '').strip()
            situacao = d.get('SituacaoLicitacao', '').strip()
            if not (codigo.isdecimal() and processo and ano_txt.isdecimal()):
                contabiliza['campos_ausentes_ou_invalidos'] += 1
                continue
            if not (0 < int(codigo) <= 2147483647 and
                    len(processo) <= 50 and len(modalidade) <= 50 and
                    len(situacao) <= 50):
                contabiliza['campos_ausentes_ou_invalidos'] += 1
                continue
            ano = int(ano_txt)
            if ano != 2018:
                contabiliza['ano_fora_recorte'] += 1
                continue
            item = (int(codigo), processo, modalidade, ano, situacao, int(ug_txt))
            anterior = licitacoes.get(item[0])
            if anterior is not None:
                contabiliza['repetidos'] += 1
                if anterior != item:
                    contabiliza['metadados_diferentes'] += 1
                    if len(exemplos_conflito) < 5:
                        exemplos_conflito.append(item[0])
                continue
            licitacoes[item[0]] = item

    except ET.ParseError as e:
        print(f'ERRO: XML invalido ou interrompido: {e}')
        return 3
    except OSError as e:
        print(f'ERRO de leitura: {e}')
        return 4

    saida = arquivo_licitacao.with_name('licitacoes_municipais_2018.csv')
    try:
        with saida.open('w', newline='', encoding='utf-8') as arq:
            writer = csv.writer(arq)
            writer.writerow(COLUNAS)
            for linha in licitacoes.values():
                writer.writerow(linha)
    except OSError as e:
        print(f'ERRO ao salvar CSV: {e}')
        return 5

    print('\nRESUMO:')
    for chave, valor in contabiliza.items():
        print(f'  {chave}: {valor}')
    print(f'  licitacoes_unicas_exportadas: {len(licitacoes)}')
    print(f'Arquivo CSV: {saida.resolve()}')
    if contabiliza['metadados_diferentes']:
        print('ATENCAO: algumas linhas do mesmo codigoPL divergiram; primeira versao mantida.')
        print(f'Exemplos de codigoPL: {exemplos_conflito}')
        print('Nao importe sem revisar essas divergencias.')
    if not licitacoes:
        print('ATENCAO: nenhuma licitacao municipal encontrada. Verifique os codigos e o arquivo.')
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print('Uso: python extrair_licitacoes_municipais_2018.py "SCA_LicitacoesDetalhes_2018.xml" "UG.xml"')
        raise SystemExit(1)
    raise SystemExit(extrair(Path(sys.argv[1]), Path(sys.argv[2])))
