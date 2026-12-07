# Verificação de consistência dos resultados exportados

Verificações executadas diretamente nos três CSVs exportados do pgAdmin:

- Arquivo da pergunta 1: **5 municípios**, **861.907 despesas**, **311.486 despesas sem favorecido identificado**;
- Arquivo da pergunta 2: **58 categorias município × procedimento**;
- Arquivo da pergunta 3: **107 categorias município × função**;
- Cada percentual de concentração (pago e empenhado, sobre denominador identificado e total) foi recalculado a partir dos valores dos respectivos CSVs, tolerância de **0,0051 ponto percentual** por arredondamento;
- Cada percentual de recorrência foi recalculado de fornecedores recorrentes / fornecedores com contrato;
- Para os cinco municípios, somatórios da pergunta 3 (quantidade, sem favorecido, valor pago total e valor pago identificado) foram comparados aos totais correspondentes da pergunta 1, tolerância de **R$ 0,02**;
- O detalhamento da pergunta 1B foi examinado como evidência da mistura de categorias no cadastro.

**Todos os testes acima passaram.** Isso confirma consistência **interna dos CSVs**, não comparação externa com os XMLs originais nem garantia de classificação adequada de pessoas jurídicas.

| CSV | SHA-256 |
|---|---|
| `01_concentracao_municipios.csv` | `a1f683ecdab3d32a91e7ba1794caa615f1494fe20e3e4d25d2e60f75f1eef24e` |
| `02_modalidades_recorrencia.csv` | `f690e6a1eac6158ae3c434f0d1fa58cd8a75d6daab8366427d01a6c8206cd6ec` |
| `03_funcoes_diversidade.csv` | `9234a25f0daad9dfeb44b80add252e658bf5802d2ebc578604703ddcc63d8c65` |
