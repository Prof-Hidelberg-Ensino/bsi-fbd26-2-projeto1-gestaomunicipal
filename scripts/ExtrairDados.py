"""[ALTERADO 2026-12 reorganização: movido para scripts/] PROTÓTIPO HISTÓRICO: API de despesas ESTADUAIS, NÃO carga municipal final.
Mantido somente para documentar a exploração inicial da fonte.
Não execute para reconstruir o banco gestao_publica_municipal.
Requer FBD_PG_PASSWORD definida no ambiente; jamais comite credenciais.
"""
import os
# A API limita requisições muito amplas, o que nos obriga a extrair os dados
# de forma "quebrada", dividindo em anos por exemplo. Esse é o exemplo de código
# para extração da entidade de Despesas Estaduais, podendo haver adaptações para
# extração de outras entidades.

import requests
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# 1. Configurações de Conexão com o PostgreSQL
# Altere essas variáveis com os dados do seu banco de dados
DB_USER = 'postgres'
DB_PASS = os.environ.get("FBD_PG_PASSWORD")
if not DB_PASS:
    raise SystemExit("Defina FBD_PG_PASSWORD no ambiente para usar este protótipo.")
DB_HOST = 'localhost'  # Ou o IP/URL de onde o banco está hospedado
DB_PORT = '5432'  # Porta padrão do PostgreSQL
DB_NAME = 'FBD'
NOME_DA_TABELA = 'dados_tce_pe'

# 2. Cria a "Engine" do SQLAlchemy (O motor de conexão)
string_conexao = URL.create("postgresql+psycopg2", username=DB_USER, password=DB_PASS, host=DB_HOST, port=int(DB_PORT), database=DB_NAME)
engine = create_engine(string_conexao)

# Defina o ano inicial e final para a extração
ano_inicial = 2020
ano_final = 2024

for ano in range(ano_inicial, ano_final + 1):
    print(f"Buscando e processando dados do ano {ano}...")

    # Substitua pela URL exata da sua requisição, usando o filtro de ano
    url = f"https://sistemas.tce.pe.gov.br/DadosAbertos/DespesasEstaduais!json?ANO_CONTRATO={ano}"

    try:
        response = requests.get(url, timeout=60)

        if response.status_code == 200:
            json_completo = response.json()

            # Navega pelo JSON do TCE-PE para pegar apenas a lista de dados reais
            # Usamos usar .get() para evitar que o código quebre caso a API mude algo
            dados = json_completo.get('resposta', {}).get('conteudo', [])

            if not dados:
                print(f" ---> Aviso: Nenhum dado encontrado na API para o ano {ano}.")
                continue  # Pula para o próximo ano

            # Converte a resposta daquele ano específico para um DataFrame
            df = pd.DataFrame(dados)

            # Limpeza rápida de quebras de linha e retornos de carro, caso existam
            df = df.replace({'\n': ' ', '\r': ''}, regex=True)

            # 3. Envia o DataFrame diretamente para o PostgreSQL
            # O parâmetro if_exists='append' adiciona os novos dados à tabela existente.
            # Se for a primeira vez que rodar, a tabela será criada automaticamente.
            df.to_sql(
                name=NOME_DA_TABELA,
                con=engine,
                if_exists='append',
                index=False
            )
            print(f" ---> Dados de {ano} inseridos com sucesso!")

        else:
            print(f"Erro na requisição para {ano}: {response.status_code}")

    except Exception as e:
        print(f"Falha ao processar {ano}: {e}")

print("Integração concluída!")

# Código gerado com auxílio de IA
# https://gemini.google.com/share/d83eaa5d040f?skid=4e1031c0-6b50-4c47-a687-33d5041d3d1f