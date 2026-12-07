# Análise da Gestão Pública Municipal — TCE-PE

**UFRPE · UAST · Sistemas de Informação · Fundamentos de Banco de Dados · 2026.2**  
Projeto acadêmico: análise da concentração dos gastos públicos municipais e sua relação com favorecidos e contratações públicas.

## Em uma frase

Organizamos informações municipais do TCE-PE em seis tabelas PostgreSQL e usamos consultas SQL para comparar a concentração dos pagamentos identificados, a recorrência de contratados por procedimento e a diversidade dos credores por função orçamentária.

## Fonte e recorte

- Fonte: arquivos **XML TomeConta do TCE-PE**, convertidos e reconciliados em Python/CSV, posteriormente importados no PostgreSQL.
- Despesas: **2018–2024**; base ampla de 185 municípios de Pernambuco.
- Comparação ilustrativa: **Caruaru, Petrolina, Recife, Salgueiro e Serra Talhada** (seleção exploratória; não representa amostragem estatística de Pernambuco).
- Licitações e contratos no banco também incluem registros de 2025, excluídos das análises que usam o período 2018–2024.

## Banco importado

| Tabela | Registros conferidos |
|---|---:|
| `municipio` | 185 |
| `unidade_gestora` | 1.496 |
| `fornecedor` | 97.374 |
| `licitacao` | 173.440 |
| `contrato` | 162.362 |
| `despesa` | **8.854.384** |

O modelo contém seis PKs e oito FKs. O DER e o dicionário atualizados estão em [`docs/`](docs/).

![DER vigente](docs/DER_ATUAL.png)

## Questões que o banco permite investigar

1. Que proporção dos valores pagos e empenhados, **entre os favorecidos identificados**, se concentra nos cinco maiores em cada município?
2. Como varia a recorrência dos fornecedores contratados entre **procedimentos de contratação registrados** (diferenciando modalidades licitatórias e dispensa/inexigibilidade)?
3. Como variam diversidade de favorecidos e concentração de pagamentos identificados entre **funções orçamentárias**, como Saúde e Educação?

### Resultados descritivos (2018–2024, cinco municípios)

- Concentração dos cinco maiores **por valor pago com identificação**: Petrolina **57,94%**; Serra Talhada **27,97%**. Esse indicador **não representa automaticamente a concentração entre empresas comerciais**.
- Em Pregão Eletrônico, a recorrência de fornecedores entre processos distintos variou; Serra Talhada registrou **41,37%** e Petrolina **22,60%** nos resultados exportados. Associação descritiva, sem inferência de irregularidade.
- Em Saúde e Educação, Caruaru apresentou as maiores contagens brutas de favorecidos distintos do grupo de municípios. Maior número de favorecidos não prova melhor gestão.

**Dashboard:** [`dashboard/index.html`](dashboard/index.html) — HTML estático, com resultados agregados incorporados dos CSVs; a versão completa usa recursos externos de apresentação e requer internet. Não é conectado em tempo real ao PostgreSQL.

**Consultas e resultados:** [`sql/02_consultas_3_perguntas_2018_2024.sql`](sql/02_consultas_3_perguntas_2018_2024.sql) e [`resultados/`](resultados/). Interpretação e verificações: [`docs/RELATORIO_DAS_3_PERGUNTAS.md`](docs/RELATORIO_DAS_3_PERGUNTAS.md), [`docs/VALIDACAO_DOS_RESULTADOS.md`](docs/VALIDACAO_DOS_RESULTADOS.md).

## Modelagem e entrega técnica

- [Entregável 2ª VA consolidado](Entregavel_01_2aVA_Gestao_Publica_Municipal_final.md): alterações de DER, modelo relacional, avaliação da normalização, DDL demonstrativo, carga e localização do dump.
- [Dicionário de dados real](docs/DICIONARIO_DE_DADOS.md) — 36 colunas das seis tabelas.
- [Normalização e recomendações do professor](docs/NORMALIZACAO_E_RECOMENDACOES.md): 1FN/2FN analisadas; 3FN **não comprovada integralmente**. Programa, ação e elemento de despesa ainda não foram modelados.
- [Extração e proveniência](docs/ETL_E_PROVENIENCIA.md) e [scripts locais do ETL](etl/README.md) — exigem XMLs e o layout de pastas do projeto original.
- [DDL de referência](sql/01_estrutura_REFERENCIA_banco_vazio.sql) — **não executar no banco já populado**; para restauração fiel, usar o dump original.
- [Validação no PostgreSQL](sql/03_verificacao_banco.sql).
- [Views opcionais](sql/04_views_OPCIONAIS_nao_implementadas.sql) — propostas, **não executadas**.

## Limitações essenciais

- **4.215.227 despesas (47,6%)** não possuem fornecedor/favorecido identificado. Os percentuais por favorecido usam denominador identificado; informe também a cobertura monetária.
- O cadastro denominado `fornecedor` inclui folha de pagamento, fundos e órgãos públicos. Por isso o estudo descreve **favorecidos/credores identificados**, e não exclusivamente empresas.
- **Todas as 8.854.384 despesas** estão sem vínculo direto com contrato. Não é possível atribuir pagamentos a modalidades licitatórias pelo campo `id_contrato` nem verificar se o favorecido pago coincide com o contratual.
- **2.004 contratos** não têm licitação vinculada.
- `valor_liquido` não foi validado como sinônimo contábil de `valor_liquidado`; `data_assinatura` pode conter início de vigência para parte da carga.
- Os resultados foram conferidos **internamente** nos CSVs; não foi feita auditoria independente completa de cada XML.

## Backup e reprodução

- Dump criado: **`gestao_publica_municipal_backup.sql`** (formato Plain, aproximadamente 946 MiB). O arquivo está **fora do GitHub** por tamanho e possível presença de identificadores pessoais.
- **Local do dump:** cópia local do responsável pela base e armazenamento restrito no Drive da equipe. **A equipe deve acrescentar a localização/link privado correto antes da entrega final**; não inserir link público sem revisão de privacidade.
- [Guia de restauração](docs/GUIA_RESTAURACAO_BACKUP.md). Uma restauração completa e independente **ainda não foi confirmada**.
- O pacote contém SQLs e scripts de preparação de CSVs, porém **não inclui os XMLs, todos os pré-requisitos de carga nem uma restauração executada**; a reconstituição mais direta da base ocorre via dump.

## Segurança, ética e repositório

`ExtrairDados.py` e `MigraDados.py` são **protótipos históricos**, não a carga municipal final; foram removidas as senhas de texto simples nesta versão. **A equipe ainda deve revogar senhas antigas e revisar o histórico dos commits antes de tornar o GitHub público.** Veja [`docs/SEGURANCA_ANTES_DE_PUBLICAR.md`](docs/SEGURANCA_ANTES_DE_PUBLICAR.md).

**Equipe:** nomes e responsabilidades devem ser confirmados com os cinco integrantes, pois os documentos históricos do repositório apresentam divergências.  
**Professor:** Hidelberg O. Albuquerque.
