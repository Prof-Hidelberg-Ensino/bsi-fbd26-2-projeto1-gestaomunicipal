"""[ALTERADO 2026-12 reorganização: movido para scripts/] PROTÓTIPO HISTÓRICO de migração SQL Server -> PostgreSQL.
NÃO é o ETL executado na carga municipal XML/CSV 2018–2024.
Possui divergências de IDs, chaves e nomes da fonte e pode falhar ou duplicar dados.
Execução DESABILITADA por padrão. Não executar no banco populado.
"""
import os
if os.environ.get("FBD_MIGRACAO_LEGADA_HABILITADA") != "SIM":
    raise SystemExit("Protótipo legado desabilitado. Veja docs/ETL_E_PROVENIENCIA.md.")
import pandas as pd
from sqlalchemy import create_engine, text

# ==============================================================================
# 1. CONFIGURAÇÃO DAS CONEXÕES
# ==============================================================================
# SQL Server Developer (Autenticação do Windows)
# Se o seu SQL Server Developer for instância padrão, use apenas 'localhost'
SQL_SERVER_CONN = (
    "mssql+pyodbc://localhost/TomeConta?"
    "driver=ODBC+Driver+17+for+SQL+Server&Trusted_Connection=yes"
)

# PostgreSQL (Ajuste 'sua_senha' e o nome do banco criado no Passo 1)
POSTGRES_CONN = os.environ.get("FBD_POSTGRES_URL")
if not POSTGRES_CONN:
    raise SystemExit("Defina FBD_POSTGRES_URL no ambiente; não inclua senha no código.")

engine_sql = create_engine(SQL_SERVER_CONN)
engine_pg = create_engine(POSTGRES_CONN)


def limpar_doc(doc):
    if pd.isna(doc):
        return None
    limpo = ''.join(filter(str.isdigit, str(doc)))
    return limpo if limpo else str(doc).strip()


print("Iniciando extração e transformação dos dados (>= 2018)...\n")

# ==============================================================================
# 2. MUNICÍPIO
# ==============================================================================
print("1/6 Processando tabela: municipio...")
query_mun = """
SELECT DISTINCT
    LTRIM(RTRIM(CODIGO)) AS id_municipio,
    LTRIM(RTRIM(NOME)) AS nome,
    CodigoIBGE AS codigo_ibge,
    CodigoSagres AS codigo_tce
FROM dbo.MUNICIPIO
"""
df_mun = pd.read_sql(query_mun, engine_sql).drop_duplicates(subset=['id_municipio'])

# Adiciona município genérico caso existam UGs sem código válido
if '0000' not in df_mun['id_municipio'].values:
    df_mun = pd.concat([df_mun, pd.DataFrame([{
        'id_municipio': '0000', 'nome': 'NÃO INFORMADO / ESTADUAL', 'codigo_ibge': None, 'codigo_tce': None
    }])], ignore_index=True)

df_mun.to_sql('municipio', engine_pg, if_exists='append', index=False)
municipios_validos = set(df_mun['id_municipio'])

# ==============================================================================
# 3. UNIDADE GESTORA
# ==============================================================================
print("2/6 Processando tabela: unidade_gestora...")
query_ug = """
SELECT DISTINCT
    ID_UNIDADE_GESTORA AS id_unidade_gestora,
    LTRIM(RTRIM(ORGAO)) AS nome,
    LTRIM(RTRIM(CODIGOMUNICIPIO)) AS id_municipio
FROM dbo.UG
WHERE ID_UNIDADE_GESTORA IS NOT NULL
"""
df_ug = pd.read_sql(query_ug, engine_sql).drop_duplicates(subset=['id_unidade_gestora'])
df_ug['id_municipio'] = df_ug['id_municipio'].apply(lambda x: x if x in municipios_validos else '0000')

df_ug.to_sql('unidade_gestora', engine_pg, if_exists='append', index=False)
ugs_validas = set(df_ug['id_unidade_gestora'])

# ==============================================================================
# 4. LICITAÇÃO (>= 2018)
# ==============================================================================
print("3/6 Processando tabela: licitacao (>= 2018)...")
query_lic = """
SELECT DISTINCT
    codigoPL AS id_licitacao,
    LTRIM(RTRIM(NumeroProcesso)) AS codigo_processo,
    LTRIM(RTRIM(NomeModalidade)) AS modalidade,
    COALESCE(AnoModalidade, AnoProcesso) AS ano,
    LTRIM(RTRIM(SituacaoLicitacao)) AS situacao,
    codigoUG AS id_unidade_gestora
FROM dbo.SCA_LicitacoesDetalhes
WHERE codigoPL IS NOT NULL 
  AND codigoUG IS NOT NULL
  AND COALESCE(AnoModalidade, AnoProcesso) >= 2018
"""
df_lic = pd.read_sql(query_lic, engine_sql).drop_duplicates(subset=['id_licitacao'])
# Filtra apenas UGs existentes para respeitar a FK
df_lic = df_lic[df_lic['id_unidade_gestora'].isin(ugs_validas)]

df_lic.to_sql('licitacao', engine_pg, if_exists='append', index=False)
lics_validas = set(df_lic['id_licitacao'])

# ==============================================================================
# 5. FORNECEDOR (Consolidando SCA_Pessoa + Contratos + Despesas >= 2018)
# ==============================================================================
print("4/6 Processando tabela: fornecedor...")
query_forn = """
SELECT DISTINCT LTRIM(RTRIM(CPFCNPJ)) AS doc, LTRIM(RTRIM(Nome)) AS nome FROM dbo.SCA_Pessoa WHERE CPFCNPJ IS NOT NULL
UNION
SELECT DISTINCT LTRIM(RTRIM(CPFCNPJContratado)) AS doc, LTRIM(RTRIM(NomeContratado)) AS nome FROM dbo.SCA_Contrato WHERE AnoContrato >= 2018 AND CPFCNPJContratado IS NOT NULL
UNION
SELECT DISTINCT LTRIM(RTRIM(CPF_CNPJ)) AS doc, LTRIM(RTRIM(NOME_FORNECEDOR)) AS nome FROM dbo.SCA_Despesas WHERE ANO_REFERENCIA >= 2018 AND CPF_CNPJ IS NOT NULL
"""
df_forn_raw = pd.read_sql(query_forn, engine_sql)
df_forn_raw['id_fornecedor'] = df_forn_raw['doc'].apply(limpar_doc)
df_forn_raw = df_forn_raw.dropna(subset=['id_fornecedor'])
df_forn_raw['nome_razao_social'] = df_forn_raw['nome'].fillna('FORNECEDOR NÃO IDENTIFICADO')

df_forn = df_forn_raw[['id_fornecedor', 'doc', 'nome_razao_social']].rename(columns={'doc': 'cnpj_cpf'})
df_forn = df_forn.drop_duplicates(subset=['id_fornecedor'])

# Registro padrão caso alguma despesa ou contrato venha sem CPF/CNPJ
df_forn = pd.concat([df_forn, pd.DataFrame([{
    'id_fornecedor': 'NAO_INFORMADO', 'cnpj_cpf': '00000000000', 'nome_razao_social': 'CREDOR NÃO INFORMADO'
}])], ignore_index=True).drop_duplicates(subset=['id_fornecedor'])

df_forn.to_sql('fornecedor', engine_pg, if_exists='append', index=False, chunksize=10000)
fornecedores_validos = set(df_forn['id_fornecedor'])

# ==============================================================================
# 6. CONTRATO (>= 2018)
# ==============================================================================
print("5/6 Processando tabela: contrato (>= 2018)...")
query_cont = """
SELECT DISTINCT
    CodigoContrato AS id_contrato,
    LTRIM(RTRIM(NumeroContrato)) AS numero_contrato,
    CAST(DataInicioVigencia AS DATE) AS data_assinatura,
    CAST(ValorContrato AS NUMERIC(18,2)) AS valor_contrato,
    CodigoUJ AS id_unidade_gestora,
    CodigoPL AS id_licitacao,
    LTRIM(RTRIM(CPFCNPJContratado)) AS doc_fornecedor
FROM dbo.SCA_Contrato
WHERE AnoContrato >= 2018 
  AND CodigoContrato IS NOT NULL
  AND CodigoUJ IS NOT NULL
"""
df_cont = pd.read_sql(query_cont, engine_sql).drop_duplicates(subset=['id_contrato'])
df_cont = df_cont[df_cont['id_unidade_gestora'].isin(ugs_validas)]

# Trata FK opcional de Licitação (0,1)
df_cont['id_licitacao'] = df_cont['id_licitacao'].apply(
    lambda x: int(x) if pd.notna(x) and int(x) in lics_validas else None)

# Trata FK obrigatória de Fornecedor (1,1)
df_cont['id_fornecedor'] = df_cont['doc_fornecedor'].apply(limpar_doc)
df_cont['id_fornecedor'] = df_cont['id_fornecedor'].apply(lambda x: x if x in fornecedores_validos else 'NAO_INFORMADO')
df_cont = df_cont.drop(columns=['doc_fornecedor'])

df_cont.to_sql('contrato', engine_pg, if_exists='append', index=False, chunksize=10000)
contratos_validos = set(df_cont['id_contrato'])

# ==============================================================================
# 7. DESPESA (>= 2018) - Carga em lotes (chunks) devido ao volume de dados
# ==============================================================================
print("6/6 Processando tabela: despesa (>= 2018) em lotes...")

# Trazendo vínculo com contrato via SCA_DespesasEstaduais ou deixando nulo conforme cardinalidade (0,1)
query_desp = """
SELECT
    LTRIM(RTRIM(ID_EMPENHO)) AS id_despesa,
    CAST(DATA_EMPENHO AS DATE) AS data_empenho,
    LTRIM(RTRIM(NUMERO_EMPENHO)) AS numero_empenho,
    ANO_REFERENCIA AS ano_referencia,
    CAST(VALOR_EMPENHADO AS NUMERIC(18,2)) AS valor_empenhado,
    CAST(VALOR_PAGO AS NUMERIC(18,2)) AS valor_pago,
    CAST(VALOR_LIQUIDADO AS NUMERIC(18,2)) AS valor_liquido,
    LTRIM(RTRIM(FUNCAO)) AS funcao,
    LTRIM(RTRIM(SUBFUNCAO)) AS subfuncao,
    ID_UNIDADE_GESTORA AS id_unidade_gestora,
    LTRIM(RTRIM(CPF_CNPJ)) AS doc_fornecedor
FROM dbo.SCA_Despesas
WHERE ANO_REFERENCIA >= 2018
  AND ID_EMPENHO IS NOT NULL
  AND ID_UNIDADE_GESTORA IS NOT NULL
"""

total_inserido = 0
ids_despesa_vistos = set()

for chunk in pd.read_sql(query_desp, engine_sql, chunksize=50000):
    # Remove duplicatas internas e entre lotes
    chunk = chunk.drop_duplicates(subset=['id_despesa'])
    chunk = chunk[~chunk['id_despesa'].isin(ids_despesa_vistos)]
    ids_despesa_vistos.update(chunk['id_despesa'])

    # Filtra UGs válidas
    chunk = chunk[chunk['id_unidade_gestora'].isin(ugs_validas)]

    # Mapeia fornecedor
    chunk['id_fornecedor'] = chunk['doc_fornecedor'].apply(limpar_doc)
    chunk['id_fornecedor'] = chunk['id_fornecedor'].apply(lambda x: x if x in fornecedores_validos else 'NAO_INFORMADO')

    # Cardinalidade (0,1) com Contrato: SCA_Despesas municipal não possui FK direta de contrato no schema bruto
    chunk['id_contrato'] = None

    chunk = chunk.drop(columns=['doc_fornecedor'])

    chunk.to_sql('despesa', engine_pg, if_exists='append', index=False, method='multi', chunksize=5000)
    total_inserido += len(chunk)
    print(f"   -> {total_inserido} registros de despesas inseridos...")

print("\nMigração concluída com sucesso!")