# Dicionário de dados — Gestão Pública Municipal

> Projeto Fundamentos de Banco de Dados | Dados municipais de Pernambuco (TCE-PE / TomeConta)
> **Fonte do esquema:** exportação de `information_schema.columns` fornecida pelo grupo em 05/12/2026.
> **Fonte das contagens e vínculos:** consultas realizadas no pgAdmin e conferidas pelo grupo.

## Visão geral

| Tabela | Registros importados | Colunas | Finalidade |
|---|---:|---:|---|
| `municipio` | 185 | 4 | Cadastro dos 185 municípios de Pernambuco e seus códigos de identificação. |
| `unidade_gestora` | 1.496 | 3 | Órgãos e unidades municipais responsáveis por licitações, contratos e despesas. |
| `fornecedor` | 97.374 | 3 | Pessoas físicas ou jurídicas identificadas nos registros de contratos e despesas. |
| `licitacao` | 173.440 | 6 | Processos de licitação, incluindo modalidade licitatória e situação. |
| `contrato` | 162.362 | 7 | Contratos municipais com fornecedor e unidade gestora, com referência opcional à licitação. |
| `despesa` | 8.854.384 | 13 | Lançamentos de empenho e valores de despesas municipais do período de 2018 a 2024. |

**Total: 36 colunas, 6 tabelas e 8 chaves estrangeiras.**

### Convenções

- **PK**: chave primária do modelo adotado; os campos `id_*` são identificadores e o de despesa é gerado por identidade.
- **FK**: chave estrangeira confirmada pela consulta de restrições do banco.
- **Nulo?**: resultado de `information_schema.columns` (`SIM` = opcional, `NÃO` = obrigatório).
- Os campos `NUMERIC` aparecem sem precisão/escala porque o CSV de metadados não incluiu `numeric_precision` e `numeric_scale`.
- Nenhuma chave natural (`codigo_processo`, `numero_contrato`, `numero_empenho`, `cnpj_cpf`) deve ser considerada única apenas pelo nome.

## Tabelas e atributos

### `municipio` — Município

Cadastro dos 185 municípios de Pernambuco e seus códigos de identificação.

| Coluna | Tipo | Chave | Nulo? | Descrição |
|---|---|---|---|---|
| `id_municipio` | `INTEGER` | PK | NÃO | Identificador interno do município. |
| `nome` | `VARCHAR(100)` | — | NÃO | Nome do município. |
| `codigo_ibge` | `INTEGER` | — | SIM | Código do município no IBGE, quando informado. |
| `codigo_tce` | `INTEGER` | — | SIM | Código do município no TCE-PE, quando informado. |

### `unidade_gestora` — Unidade gestora

Órgãos e unidades municipais responsáveis por licitações, contratos e despesas.

| Coluna | Tipo | Chave | Nulo? | Descrição |
|---|---|---|---|---|
| `id_unidade_gestora` | `INTEGER` | PK | NÃO | Identificador interno da unidade gestora. |
| `nome` | `VARCHAR(200)` | — | NÃO | Denominação da unidade gestora. |
| `id_municipio` | `INTEGER` | FK → `municipio.id_municipio` | NÃO | Município ao qual a unidade gestora pertence. |

### `fornecedor` — Fornecedor

Pessoas físicas ou jurídicas identificadas nos registros de contratos e despesas.

| Coluna | Tipo | Chave | Nulo? | Descrição |
|---|---|---|---|---|
| `id_fornecedor` | `INTEGER` | PK | NÃO | Identificador interno do fornecedor. |
| `cnpj_cpf` | `VARCHAR(18)` | — | NÃO | CPF ou CNPJ informado na fonte, sujeito a mascaramento e limitações de identificação. |
| `nome_razao_social` | `VARCHAR(150)` | — | NÃO | Nome ou razão social do fornecedor. |

### `licitacao` — Licitação

Processos de licitação, incluindo modalidade licitatória e situação.

| Coluna | Tipo | Chave | Nulo? | Descrição |
|---|---|---|---|---|
| `id_licitacao` | `INTEGER` | PK | NÃO | Identificador interno da licitação. |
| `codigo_processo` | `VARCHAR(50)` | — | NÃO | Código do processo licitatório na origem. |
| `modalidade` | `VARCHAR(50)` | — | SIM | Modalidade da licitação; não confundir com modalidade de aplicação orçamentária. |
| `ano` | `INTEGER` | — | SIM | Ano associado ao processo de licitação. |
| `situacao` | `VARCHAR(50)` | — | SIM | Situação informada para o processo. |
| `id_unidade_gestora` | `INTEGER` | FK → `unidade_gestora.id_unidade_gestora` | NÃO | Unidade gestora responsável pelo processo. |

### `contrato` — Contrato

Contratos municipais com fornecedor e unidade gestora, com referência opcional à licitação.

| Coluna | Tipo | Chave | Nulo? | Descrição |
|---|---|---|---|---|
| `id_contrato` | `INTEGER` | PK | NÃO | Identificador interno do contrato. |
| `numero_contrato` | `VARCHAR(50)` | — | NÃO | Número do contrato na origem. |
| `data_assinatura` | `DATE` | — | SIM | Data registrada no campo; em parte dos dados importados pode corresponder ao início da vigência, e não à assinatura efetiva. |
| `valor_contrato` | `NUMERIC` | — | SIM | Valor do contrato registrado na origem. |
| `id_unidade_gestora` | `INTEGER` | FK → `unidade_gestora.id_unidade_gestora` | NÃO | Unidade gestora responsável pelo contrato. |
| `id_fornecedor` | `INTEGER` | FK → `fornecedor.id_fornecedor` | NÃO | Fornecedor associado ao contrato. |
| `id_licitacao` | `INTEGER` | FK → `licitacao.id_licitacao` | SIM | Licitação associada, quando foi possível estabelecer um vínculo. |

### `despesa` — Despesa

Lançamentos de empenho e valores de despesas municipais do período de 2018 a 2024.

| Coluna | Tipo | Chave | Nulo? | Descrição |
|---|---|---|---|---|
| `id_despesa` | `BIGINT` | PK; IDENTITY | NÃO | Identificador interno gerado automaticamente pelo PostgreSQL (BIGINT identity). |
| `data_empenho` | `DATE` | — | SIM | Data informada para o empenho. |
| `numero_empenho` | `VARCHAR(50)` | — | SIM | Número textual do empenho. |
| `ano_referencia` | `INTEGER` | — | SIM | Ano de referência utilizado na importação e nas análises. |
| `valor_empenhado` | `NUMERIC` | — | SIM | Valor empenhado informado no registro. |
| `valor_pago` | `NUMERIC` | — | SIM | Valor pago informado no registro. |
| `funcao` | `VARCHAR(100)` | — | SIM | Classificação da função orçamentária preservada como texto. |
| `subfuncao` | `VARCHAR(100)` | — | SIM | Classificação da subfunção orçamentária preservada como texto. |
| `valor_liquido` | `NUMERIC` | — | SIM | Valor capturado como líquido na origem/ETL; verificar seu significado contábil antes de rotular como valor liquidado. |
| `id_unidade_gestora` | `INTEGER` | FK → `unidade_gestora.id_unidade_gestora` | NÃO | Unidade gestora do lançamento, sempre preenchida na importação. |
| `id_fornecedor` | `INTEGER` | FK → `fornecedor.id_fornecedor` | SIM | Fornecedor identificado, quando há identificador confiável. |
| `id_contrato` | `INTEGER` | FK → `contrato.id_contrato` | SIM | Referência opcional ao contrato; atualmente todos os 8.854.384 registros estão sem esse vínculo. |
| `id_empenho_origem` | `VARCHAR(50)` | — | SIM | Identificador do empenho na origem; deve ser interpretado em conjunto com o ano e a unidade gestora. |

## Relacionamentos (8 FKs)

| Origem | Campo | Destino | Obrigatório na origem? |
|---|---|---|---|
| `unidade_gestora` | `id_municipio` | `municipio.id_municipio` | Sim |
| `licitacao` | `id_unidade_gestora` | `unidade_gestora.id_unidade_gestora` | Sim |
| `contrato` | `id_unidade_gestora` | `unidade_gestora.id_unidade_gestora` | Sim |
| `contrato` | `id_fornecedor` | `fornecedor.id_fornecedor` | Sim |
| `contrato` | `id_licitacao` | `licitacao.id_licitacao` | Não (permite NULL) |
| `despesa` | `id_unidade_gestora` | `unidade_gestora.id_unidade_gestora` | Sim |
| `despesa` | `id_fornecedor` | `fornecedor.id_fornecedor` | Não (permite NULL) |
| `despesa` | `id_contrato` | `contrato.id_contrato` | Não (permite NULL) |

## Conferências realizadas

- Os quantitativos das seis tabelas correspondem aos valores conferidos no PostgreSQL.
- Há **8.854.384** despesas de 2018 a 2024, distribuídas conforme a tabela a seguir.

| Ano | Despesas |
|---|---:|
| 2018 | 1.033.953 |
| 2019 | 1.118.757 |
| 2020 | 1.085.493 |
| 2021 | 1.169.909 |
| 2022 | 1.410.819 |
| 2023 | 1.452.399 |
| 2024 | 1.583.054 |

- **4.215.227 despesas (47,61%)** sem fornecedor identificado; **4.639.157** com fornecedor identificado.
- **8.854.384 despesas** com `id_contrato IS NULL` (nenhum vínculo despesa–contrato comprovado no banco).
- **0 despesas** sem unidade gestora.
- **162.362 contratos**, dos quais **2.004** sem licitação vinculada; nenhum contrato sem fornecedor ou unidade gestora.
- A existência de uma FK não comprova, por si só, o preenchimento do relacionamento.

## Limitações e cuidados de interpretação

1. **Concentração de fornecedores:** distinguir cobertura do conjunto total de despesas da cobertura dos fornecedores identificados. Não atribuir gastos sem identificação a um fornecedor.
2. **Despesas e modalidades de licitação:** como `despesa.id_contrato` está integralmente `NULL`, **não associar diretamente gastos a modalidades licitatórias**. A tabela `licitacao.modalidade` descreve processos licitatórios, não modalidade de aplicação orçamentária (p. ex., “Aplicações Diretas”).
3. **Períodos diferentes:** despesas são de 2018–2024; licitações e contratos importados incluem 2025. As consultas comparáveis devem aplicar filtros de ano consistentes.
4. **Datas contratuais:** `contrato.data_assinatura` pode representar, em parte dos dados tratados, o início da vigência em vez da assinatura; não usar como prova da data original sem conferência.
5. **`valor_liquido`:** não apresentar como “valor liquidado” sem validar o significado contábil da coluna em relação à fonte e ao script de extração.
6. **Empenhos:** `id_empenho_origem` pode se repetir entre unidades gestoras. A reconciliação dos CSVs considerou `(ano_referencia, id_unidade_gestora, id_empenho_origem)` para evitar exclusões indevidas.
7. **CPF/CNPJ:** parte dos documentos de fornecedor na origem pode estar mascarada ou incompleta; evitar publicar dados pessoais identificáveis nos exemplos.
8. **Normalização:** função e subfunção foram mantidas como texto em `despesa`; programa, ação, elemento e outras dimensões não constam das seis tabelas. Documentar esse recorte frente às observações do professor.
9. **Integridade:** contagens, restrições e somas calculadas no PostgreSQL não substituem uma conferência independente dos valores com os XMLs do TCE-PE nem um teste de restauração do backup.

## Consulta opcional: precisão de campos numéricos

```sql
SELECT table_name, column_name, numeric_precision, numeric_scale
FROM information_schema.columns
WHERE table_schema = 'public' AND data_type = 'numeric'
ORDER BY table_name, ordinal_position;
```

## Consulta opcional: chaves primárias declaradas no banco

```sql
SELECT tc.table_name, kcu.column_name
FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu
  ON kcu.constraint_name = tc.constraint_name
 AND kcu.table_schema = tc.table_schema
WHERE tc.constraint_type = 'PRIMARY KEY' AND tc.table_schema = 'public'
ORDER BY tc.table_name, kcu.ordinal_position;
```

## Arquivo do diagrama

O modelo entidade-relacionamento está no arquivo `DER_gestao_publica_municipal.mmd` (editável em Mermaid) e em versões `SVG` / `PNG`.
