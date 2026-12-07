# Relatório final da análise exploratória — Gestão Pública Municipal

**Projeto:** Fundamentos de Banco de Dados — TCE-PE/TomeConta  
**Período das despesas:** 2018–2024  
**Municípios comparados:** Recife, Caruaru, Petrolina, Salgueiro e Serra Talhada  
**Situação:** interpretação descritiva concluída com base nos CSVs gerados pela equipe. **Não substitui auditoria nem demonstra conformidade integral com 3FN.**

## 1. Resumo executivo

Foram examinados **861.907** registros de despesa em cinco municípios. Desse total, **311.486** (**36,14%**) não têm favorecido identificado. A base completa de despesas contempla **8.854.384** registros de 2018 a 2024, de 185 municípios; a comparação é **intencional e exploratória**, não uma amostra estatisticamente representativa.

**Decisão metodológica para esta entrega:** chamar o objeto das perguntas 1 e 3 de **favorecidos/credores identificados**, pois o cadastro `fornecedor` contém também folha de pagamento, órgãos públicos, previdência e tributos. **Não afirmar que os indicadores representam apenas empresas contratadas.** Evitamos um filtro por nome ou CNPJ sem critério validado, que poderia excluir ou classificar indevidamente favorecidos. A pergunta original sobre *empresas fornecedoras* fica respondida apenas parcialmente; sua quantificação exclusiva requer investigação adicional.

## 2. Pergunta 1 — Concentração dos valores pagos e empenhados

**Pergunta original:** qual parcela do valor pago e empenhado se concentra nos cinco maiores fornecedores?

| Município | Top 5 / pago identificado | Top 5 / empenhado identificado | Top 5 / pago total | Cobertura do valor pago | Registros sem identificação |
|---|---:|---:|---:|---:|---:|
| Caruaru | 57,20% | 56,40% | 51,09% | 89,33% | 50,65% |
| Petrolina | 57,94% | 58,18% | 57,01% | 98,39% | 25,19% |
| Recife | 45,17% | 41,55% | 44,71% | 98,97% | 28,01% |
| Salgueiro | 54,37% | 54,51% | 31,71% | 58,32% | 42,38% |
| Serra Talhada | 27,97% | 27,92% | 13,88% | 49,64% | 30,35% |

**Interpretação.** Na parcela monetária identificada, Petrolina apresenta a maior concentração do valor pago nos cinco maiores favorecidos (**57,94%**) e Serra Talhada a menor (**27,97%**). Isso não equivale a uma comparação da concentração **entre empresas comerciais**. O ranking contém registros como "Folha de Pagamento", "Receita Federal do Brasil", prefeituras e entidades previdenciárias.

**Atenção ao denominador.** Em Salgueiro, os cinco maiores representam **54,37%** do valor pago identificado, mas apenas **31,71%** do valor pago total. Em Serra Talhada, **27,97%** do identificado equivalem a **13,88%** do total. Portanto, comparar somente percentuais de registros sem `id_fornecedor` ou somente os identificados pode levar a interpretações incompletas.

Os rankings dos cinco maiores para **pagamento** e para **empenho** foram feitos separadamente. Não se deve afirmar que os dois grupos de cinco nomes são necessariamente idênticos.

## 3. Pergunta 2 — Recorrência por procedimento de contratação

**Definição:** um fornecedor é recorrente quando possui contratos associados a **duas ou mais licitações distintas** da mesma categoria, na mesma cidade. A ligação utilizada é `licitacao → contrato → fornecedor`; filtra-se `licitacao.ano` entre 2018 e 2024.

| Município | Pregão Eletrônico | Inexigibilidade |
|---|---:|---:|
| Caruaru | 23,82% (187/785) | 41,10% (127/309) |
| Petrolina | 22,60% (40/177) | 7,50% (3/40) |
| Recife | 30,39% (117/385) | 52,58% (224/426) |
| Salgueiro | 25,76% (85/330) | 33,65% (35/104) |
| Serra Talhada | 41,37% (139/336) | 21,85% (26/119) |

**Interpretação.** Nos pregões eletrônicos, a proporção de fornecedores recorrentes varia entre **22,60% em Petrolina** e **41,37% em Serra Talhada**. Em registros de inexigibilidade, varia de **7,50% em Petrolina** a **52,58% em Recife**. Os denominadores variam por categoria e município; os números entre parênteses são recorrentes/fornecedores distintos com contrato.

**Correção conceitual:** pregão e concorrência são modalidades licitatórias; dispensa e inexigibilidade integram a **contratação direta**. Em conjunto, usamos **procedimentos de contratação registrados**. O termo "Aplicações Diretas" se refere à classificação orçamentária e **não** foi usado como modalidade licitatória.

**Limite decisivo:** nenhuma despesa da carga possui `id_contrato` preenchido. Assim, esta análise **não relaciona valor pago a modalidade**, nem prova favorecimento, direcionamento, causalidade ou irregularidade. O período desta pergunta corresponde ao **ano da licitação**, e não necessariamente ao ano de assinatura do contrato.

## 4. Pergunta 3 — Diversidade e concentração por função orçamentária

| Município | Saúde: favorecidos distintos | Saúde: top 5 / valor identificado | Educação: favorecidos distintos | Educação: top 5 / valor identificado |
|---|---:|---:|---:|---:|
| Caruaru | 2.076 | 60,33% | 2.896 | 68,60% |
| Petrolina | 920 | 70,92% | 907 | 69,12% |
| Recife | 1.716 | 55,68% | 1.086 | 61,86% |
| Salgueiro | 598 | 55,04% | 568 | 67,53% |
| Serra Talhada | 780 | 39,71% | 981 | 40,94% |

**Interpretação.** Caruaru tem as maiores contagens brutas de favorecidos distintos em Saúde (**2.076**) e Educação (**2.896**) no recorte. Em Saúde, a concentração dos cinco maiores pagos identificados é maior em Petrolina (**70,92%**) e menor em Serra Talhada (**39,71%**); em Educação, maior em Petrolina (**69,12%**) e menor em Serra Talhada (**40,94%**). Contagens brutas não medem, sozinhas, concorrência de mercado ou eficiência pública.

As classificações foram agrupadas conforme `despesa.funcao` **sem padronizar/reescrever a fonte**. Foram detectadas grafias divergentes (por exemplo, "Encargos Especias" e "ENCARGOS ESPECIAIS"), o que pode dividir categorias equivalentes. "Obras" não é uma função orçamentária equivalente a Saúde ou Educação; sua análise exige recorte mais específico por subfunção/programa/ação/elemento conforme disponibilidade e validação.

## 5. Respostas curtas prontas para a apresentação

- **P1:** há concentração expressiva entre os maiores **favorecidos identificados**, mas a presença de folha de pagamento e órgãos públicos impede chamar os percentuais de concentração exclusiva entre empresas fornecedoras.
- **P2:** a recorrência varia por procedimento e município. A métrica é descritiva e não implica irregularidade; pagamentos não foram atribuídos a modalidades.
- **P3:** Saúde e Educação têm perfis diferentes de diversidade e concentração entre favorecidos identificados; os valores exigem cautela com grafias da função e cobertura dos registros.

## 6. Limitações que devem acompanhar o dashboard

1. **Favorecidos ≠ somente empresas:** sem classificação verificada, análise exclusiva de empresas não está concluída.
2. **Identificação incompleta:** na base completa, **4.215.227 de 8.854.384 despesas** (**47,61%** dos registros) estão sem `id_fornecedor`; em cada município a cobertura monetária difere da cobertura de registros.
3. **Vínculo contratual ausente na despesa:** `id_contrato` é nulo para todas as despesas importadas; **2.004 de 162.362 contratos** não foram vinculados a licitação. A ausência de vínculo não comprova ausência de contrato na realidade.
4. **Classificação orçamentária:** função/subfunção ainda são textos na tabela `despesa`; programa, ação e elemento de despesa não têm tabelas próprias na versão atual. A **normalização adicional apontada pelo professor permanece pendente**. `valor_liquido` não deve ser rotulado como "valor liquidado" sem checagem na fonte.
5. **Escolha das cidades:** cinco municípios escolhidos para comparação exploratória, sem inferência causal ou ranking de boa gestão. A seleção deve ser ratificada pela equipe.
6. **Evolução e períodos:** despesas 2018–2024; para procedimentos usa-se o ano da licitação; contagens gerais de `licitacao` e `contrato` no banco incluem 2025.

## 7. Fonte, rastreabilidade e reprodução

- Os CSVs `01_concentracao_municipios.csv` (**5 linhas**), `02_modalidades_recorrencia.csv` (**58 linhas**) e `03_funcoes_diversidade.csv` (**107 linhas**) foram exportados do pgAdmin pela equipe.
- O arquivo `CONSULTAS_COMPARACAO_5_CIDADES_2018_2024.sql` contém os blocos **1, 2 e 3** usados nos resultados, além do bloco 1B para inspeção dos cinco maiores e do bloco 0 para verificação da cobertura.
- O HTML `DASHBOARD_FINAL_ANALISE_MUNICIPAL_2018_2024.html` incorpora os dados e pode ser aberto em um navegador sem acesso ao PostgreSQL. Para renderizar gráficos e estilos completos, é preciso acesso à internet, pois há bibliotecas CDN (Chart.js, Tailwind, Lucide).
- Esta versão não executa consultas no PostgreSQL e não altera nem exporta o backup. O dump da base é mantido separadamente pela equipe.

**Status desta etapa:** análise descritiva, interpretação e dashboard **finalizados para revisão acadêmica da equipe**. Não estão concluídas a normalização física adicional, a análise exclusiva de empresas fornecedoras nem a validação de restauração do backup.
