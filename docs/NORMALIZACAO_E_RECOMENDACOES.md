# Avaliação das formas normais — estado do modelo

**Escopo:** seis tabelas reais do banco PostgreSQL `gestao_publica_municipal`, conforme
`information_schema.columns` exportado em 05/12/2026 e oito FKs verificadas pela equipe.

## Critérios

- **1FN:** colunas de valor único, sem grupos repetitivos armazenados numa célula.
- **2FN:** 1FN sem dependência parcial de atributo não-chave em relação a chave candidata.
- **3FN:** 2FN e ausência das dependências funcionais transitivas indevidas entre atributos não-chave; depende das regras de negócio e de chaves candidatas, não só de PK/FK.

## Avaliação, por tabela

| Tabela | 1FN | 2FN | 3FN | Grau declarado com as evidências atuais |
|---|---|---|---|---|
| `municipio` | Compatível | Compatível (PK simples) | Plausível; códigos oficiais e chaves candidatas não auditados | **2FN documentável; 3FN não comprovada** |
| `unidade_gestora` | Compatível | Compatível (PK simples) | Plausível; identidade da UG entre períodos não auditada | **2FN documentável; 3FN não comprovada** |
| `fornecedor` | Compatível | Compatível (PK simples) | Identificação mascarada e identidade do credor requerem estudo | **2FN documentável; 3FN não comprovada** |
| `licitacao` | Compatível | Compatível (PK simples) | Chaves naturais dependem do processo/ano/UG; não auditadas | **2FN documentável; 3FN não comprovada** |
| `contrato` | Compatível | Compatível (PK simples) | Não foram examinadas todas as dependências entre contrato, data e código | **2FN documentável; 3FN não comprovada** |
| `despesa` | Compatível | Compatível (PK simples) | `funcao` e `subfuncao` textuais repetidas; ainda requer análise de dependências | **2FN documentável; 3FN não comprovada** |

**Limite da afirmação:** PK simples afasta dependências parciais da PK; uma prova completa de 2FN exigiria examinar todas as chaves candidatas. Por isso o grau descrito é uma avaliação **preliminar do esquema**, e não certificação formal das FNs com as regras de negócio completas. Não afirmar que o PostgreSQL foi transformado para 3FN.

## Recomendações do professor e como foram tratadas

1. **Áreas de atuação:** `despesa.funcao` e `despesa.subfuncao` são classificações orçamentárias textuais. Saúde e Educação podem ser comparadas como funções; “Obras” não é automaticamente função orçamentária. O painel usa funções e declara a limitação.
2. **Entidades de referência:** uma evolução do modelo poderia criar `funcao_orcamentaria(codigo, descricao)`, `subfuncao_orcamentaria(codigo, descricao)` com chaves oficiais e dimensões complementares de `programa`, `acao` e `elemento_despesa`. Os **códigos oficiais não estão presentes** nas seis tabelas atuais; não seria correto inventá-los ou fabricar relações. Uma subfunção pode aparecer associada a diferentes funções; não assumir dependência `subfuncao -> funcao` sem verificar normas e dados.
3. **Não transformar texto arbitrariamente em chaves:** há variações de grafia (`ENCARGOS ESPECIAIS`/`Encargos Especias`). Seria necessária uma tabela de correspondência validada antes da normalização definitiva.
4. **Fornecedor da despesa x contrato:** quando `id_contrato` está preenchido, seria necessário exigir que `despesa.id_fornecedor` correspondesse a `contrato.id_fornecedor` (por exemplo, por validação na carga ou uma regra robusta no SGBD). Hoje `id_contrato` é nulo em 100% das despesas, logo o conflito **não é testável nos dados atuais**. FK independente não assegura igualdade entre fornecedores.
5. **Modalidade:** análise feita com `licitacao.modalidade`; “Aplicações Diretas” é modalidade de aplicação orçamentária, não de contratação. Dispensa/Inexigibilidade são contratações diretas e não modalidades de licitação no sentido estrito.

## Proposta de evolução (não aplicada ao banco)

Após recuperar os códigos e descrições oficiais nos XMLs, validar identificadores e cardinalidades, criar tabelas de classificação e adicionar FKs. Somente depois atualizar ETL, migrar os dados e refazer DER/backup. Esta revisão **não modifica as 8.854.384 despesas**.
