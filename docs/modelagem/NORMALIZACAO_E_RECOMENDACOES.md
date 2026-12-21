# Avaliação de normalização (1FN, 2FN e 3FN) — modelo implementado

**Projeto:** Análise da Gestão Pública Municipal — TCE-PE  
**Banco:** `gestao_publica_municipal` (PostgreSQL)  
**Escopo:** seis tabelas reais, 36 colunas, seis chaves primárias e oito chaves estrangeiras. O esquema aqui avaliado foi reconstruído dos metadados do banco fornecidos pela equipe em 05/12/2026; não houve auditoria completa das dependências funcionais com todos os dados de origem.

## 1. Critérios e metodologia

- **Primeira Forma Normal (1FN):** cada coluna representa um único valor do tipo declarado por registro; não há grupos repetidos em uma mesma coluna. A análise é do *esquema*, sem validar o conteúdo individual de todas as linhas.
- **Segunda Forma Normal (2FN):** satisfaz a 1FN e nenhum atributo não-primo depende somente de parte de uma chave candidata composta. As seis tabelas utilizam **PKs de um único atributo** (`id_*`), o que elimina dependências parciais *em relação às PKs declaradas*. A confirmação formal deve considerar também possíveis chaves candidatas naturais ainda não verificadas.
- **Terceira Forma Normal (3FN):** para toda dependência funcional não trivial `X → A`, `X` deve ser superchave **ou** `A` deve ser atributo primo (parte de alguma chave candidata). Essa verificação exige conhecer as dependências funcionais e as chaves candidatas que as regras de negócio estabelecem; **não se deduz a 3FN apenas da existência de PKs e FKs**.

**Critério de apresentação do grau:** o grau **2FN (avaliação estrutural, condicionada às chaves conhecidas)** indica o nível sustentado pelo exame do esquema disponível; **não significa que a tabela viole a 3FN**. A 3FN não foi formalmente certificada, pois não foram verificadas todas as chaves candidatas e dependências funcionais, nem o conjunto completo das regras de negócio. Isto conclui a **avaliação documental possível com as evidências atuais**, sem afirmar uma transformação do banco para 3FN.

## 2. Quadro de avaliação por tabela

| Tabela | 1FN | 2FN | 3FN | Grau sustentado com a evidência disponível |
|---|---|---|---|---|
| `municipio` | Compatível com o esquema | Compatível pela PK simples | Não certificada: falta verificar códigos e chaves alternativas | **2FN estrutural (provisória)** |
| `unidade_gestora` | Compatível com o esquema | Compatível pela PK simples | Não certificada: identidade e regras de unicidade da UG não auditadas | **2FN estrutural (provisória)** |
| `fornecedor` | Compatível com o esquema | Compatível pela PK simples | Não certificada: documentos mascarados e identificação alternativa | **2FN estrutural (provisória)** |
| `licitacao` | Compatível com o esquema | Compatível pela PK simples | Não certificada: chaves naturais e regras de processo/ano/UG | **2FN estrutural (provisória)** |
| `contrato` | Compatível com o esquema | Compatível pela PK simples | Não certificada: possível redundância entre `id_licitacao` e `id_unidade_gestora` | **2FN estrutural (provisória)** |
| `despesa` | Compatível com o esquema | Compatível pela PK simples | Não certificada: regras de classificação e de identificação do empenho não auditadas | **2FN estrutural (provisória)** |

### `municipio`

`municipio(id_municipio PK, nome, codigo_ibge, codigo_tce)` contém colunas escalares e chave primária simples, compatíveis com 1FN e 2FN. A chave declarada determina os demais campos (`id_municipio → nome, codigo_ibge, codigo_tce`). **Para certificar 3FN**, é preciso verificar se `codigo_ibge` e/ou `codigo_tce` são chaves candidatas efetivas, como se relacionam ao nome e se eventuais valores nulos ou duplicados comprometem essa identificação. Uma correspondência entre códigos oficiais não é, isoladamente, prova de violação da 3FN se os códigos forem chaves candidatas.

### `unidade_gestora`

`unidade_gestora(id_unidade_gestora PK, nome, id_municipio FK)` tem atributos escalares e PK simples, compatíveis com 1FN e 2FN. `id_municipio` aponta para `municipio`, evitando repetir os atributos do município nesta tabela. **Para certificar 3FN**, é preciso verificar se a combinação de município e nome ou outro identificador oficial constitui chave candidata e se a mesma unidade muda de identificação ou denominação ao longo dos exercícios. A simples presença de uma FK não representa dependência transitiva indevida.

### `fornecedor`

`fornecedor(id_fornecedor PK, cnpj_cpf, nome_razao_social)` tem PK simples e colunas escalares, compatíveis com 1FN e 2FN. O campo `cnpj_cpf` pode conter identificadores mascarados ou incompletos, portanto não é justificável declará-lo automaticamente como chave candidata. **Para certificar 3FN**, devem ser estudadas as chaves alternativas e a regra de identificação do credor, inclusive possíveis repetições, alterações de nome e documentos mascarados. Não é possível provar uma dependência indevida só com a definição dessas três colunas.

### `licitacao`

`licitacao(id_licitacao PK, codigo_processo, modalidade, ano, situacao, id_unidade_gestora FK)` tem PK simples e colunas escalares, compatíveis com 1FN e 2FN. `codigo_processo` não é necessariamente exclusivo entre anos ou unidades. **Para certificar 3FN**, deve-se definir e verificar a chave natural, que pode depender de código, ano e unidade gestora, e as dependências funcionais referentes à modalidade e à situação do processo. Não há evidência suficiente para declarar violação ou certificação da 3FN.

### `contrato`

`contrato(id_contrato PK, numero_contrato, data_assinatura, valor_contrato, id_unidade_gestora FK, id_fornecedor FK, id_licitacao FK opcional)` tem PK simples e colunas escalares, compatíveis com 1FN e 2FN. Há um **ponto a investigar**: uma licitação vinculada possui sua própria unidade gestora. Se a regra de negócio determinar que o contrato deva pertencer obrigatoriamente à mesma unidade gestora de sua licitação, a manutenção de `id_licitacao` e `id_unidade_gestora` em `contrato` pode introduzir redundância e a dependência `id_licitacao → id_unidade_gestora` (nos contratos vinculados), além de permitir divergências entre duas FKs independentes. Essa hipótese **não foi validada como dependência funcional em todos os contratos**; 2.004 contratos não possuem licitação associada. **Para certificar 3FN**, é preciso estabelecer a regra de negócio, auditar os vínculos e as chaves candidatas e, se a redundância for comprovada, redesenhar a restrição ou a relação.

### `despesa`

`despesa(id_despesa PK, data_empenho, numero_empenho, ano_referencia, valor_empenhado, valor_pago, funcao, subfuncao, valor_liquido, id_unidade_gestora FK, id_fornecedor FK opcional, id_contrato FK opcional, id_empenho_origem)` tem PK simples, escalaridade e identificador `BIGINT IDENTITY`, compatíveis com 1FN e 2FN. O identificador de origem pode se repetir entre unidades gestoras, portanto **não** foi assumido como chave natural isolada. As classificações `funcao` e `subfuncao` estão registradas como textos, sem códigos oficiais normalizados; existem variantes de grafia. **Repetição de textos, isoladamente, não comprova violação da 3FN**, e uma subfunção pode aparecer em funções diferentes. Não se deve assumir `subfuncao → funcao`. **Para certificar 3FN**, é preciso validar códigos/regras das classificações, possíveis dependências entre data e exercício, chaves candidatas e identidade do empenho. As 8.854.384 despesas têm `id_contrato IS NULL`; logo não se comprovou correspondência do favorecido pago com fornecedor contratual.

## 3. Conclusão da avaliação

**Resultado para entrega:** todas as seis tabelas são **compatíveis com 1FN e 2FN no exame estrutural das chaves primárias declaradas**. O **grau máximo documentável com as evidências disponíveis é 2FN, em caráter preliminar**. Não se afirma que as tabelas estejam *limitadas* à 2FN, nem que tenham sido integralmente normalizadas até a 3FN. A comprovação da 3FN exige um inventário validado das chaves candidatas, dependências funcionais e regras de negócio, além das verificações de dados indicadas acima.

Portanto, a avaliação das **três** formas normais foi registrada para cada tabela, mas **não houve alteração do esquema nem recarga** para forçar uma normalização que não pode ser demonstrada. Os limites da modelagem real são parte do resultado acadêmico.

## 4. Recomendações do professor, tratamento e evolução possível

1. **Integridade despesa–contrato–fornecedor:** se no futuro `despesa.id_contrato` for preenchido, exigir igualdade entre `despesa.id_fornecedor` e `contrato.id_fornecedor` conforme a regra de negócio; duas FKs independentes não garantem essa igualdade. Atualmente 100% das despesas têm `id_contrato NULL`, impossibilitando testar esse vínculo nos registros carregados.
2. **Modalidade de contratação:** usar `licitacao.modalidade`. “APLICAÇÕES DIRETAS” refere-se à classificação da aplicação orçamentária, **não** a uma modalidade licitatória. Dispensa e Inexigibilidade são categorias de contratação direta; não devem ser tratadas como competição entre licitantes.
3. **Funções e áreas de atuação:** `despesa.funcao` e `despesa.subfuncao` são classificações orçamentárias. Saúde e Educação podem ser analisadas como funções; “Obras” não deve ser equiparada automaticamente a função orçamentária.
4. **Classificações próprias:** caso os códigos oficiais sejam obtidos e validados nos XMLs, considerar entidades de referência para `funcao_orcamentaria`, `subfuncao_orcamentaria` e, com dados apropriados, `programa`, `acao` e `elemento_despesa`. Esses últimos atributos **não estão presentes** nas 36 colunas importadas; não foram inventadas tabelas nem FKs. A classificação precisa respeitar a possibilidade de subfunções compartilhadas entre funções.
5. **Qualidade dos valores textuais:** variações como `ENCARGOS ESPECIAIS` e `Encargos Especias` devem ser harmonizadas por mapeamento revisado; substituições arbitrárias podem confundir classes distintas.
6. **Unidade gestora de licitação e contrato:** verificar se a UG do contrato pode diferir da UG do procedimento em casos legítimos, antes de propor uma restrição ou eliminar atributos.

**Limite operacional:** essas propostas são recomendações de evolução, **não implementações** no banco populado. Não é necessário modificar as 8.854.384 despesas para concluir este relatório.

## 5. Consultas opcionais para auditoria futura (não executadas nesta revisão)

As consultas abaixo são diagnósticos; **não alteram nenhuma tabela**. Resultados positivos devem ser interpretados segundo as regras de negócio, não como prova automática de violação de forma normal.

```sql
-- Inconsistência possível entre a UG do contrato e a UG da licitação vinculada.
SELECT COUNT(*) AS contratos_ugs_divergentes
FROM public.contrato c
JOIN public.licitacao l ON l.id_licitacao = c.id_licitacao
WHERE c.id_unidade_gestora IS DISTINCT FROM l.id_unidade_gestora;

-- Identificadores de processo repetidos em uma possível chave natural.
SELECT id_unidade_gestora, ano, codigo_processo, COUNT(*) AS ocorrencias
FROM public.licitacao
GROUP BY id_unidade_gestora, ano, codigo_processo
HAVING COUNT(*) > 1
ORDER BY ocorrencias DESC;

-- Repetições não nulas de códigos oficiais de município.
SELECT codigo_ibge, COUNT(*) AS ocorrencias
FROM public.municipio
WHERE codigo_ibge IS NOT NULL
GROUP BY codigo_ibge
HAVING COUNT(*) > 1;
```

**Fontes internas:** [`DICIONARIO_DE_DADOS.md`](DICIONARIO_DE_DADOS.md), [`../../sql/01_estrutura_REFERENCIA_banco_vazio.sql`](../../sql/01_estrutura_REFERENCIA_banco_vazio.sql), [`../../sql/03_verificacao_banco.sql`](../../sql/03_verificacao_banco.sql). O DDL do repositório é uma reconstrução de referência; o dump é a fonte para restauração fiel do banco.
