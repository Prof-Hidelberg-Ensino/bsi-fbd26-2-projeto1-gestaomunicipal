# Análise da Gestão Pública Municipal

**Disciplina:** Fundamentos de Banco de Dados
**Equipe:** Emilly Mikaelly, Jhonnata Diogo, João Carlos, Mateus Gustavo e Wellignton Lucas.

---

##  Fluxo do Trabalho Executado

### Identificação e Descrição da Fonte
A fonte de dados foi o portal de Dados Abertos do Tribunal de Contas do Estado de Pernambuco (TCE-PE). 
* **Forma de extração:** Os dados foram extraídos utilizando um script em python que por sua vez utiliza a API RESTful disponibilizada pelo órgão (`sistemas.tce.pe.gov.br`).
* **Formato:** O formato final escolhido para extração foi o **JSON** (`!json`), devido a problemas encontrados no formato XML.

### Análise Preliminar e Problemas Encontrados
Problemas encontrados:
- **Dados "Sujos" no XML:** A extração por endpoint `!xml` resultou em falhas por conter caracteres inválidos e/ou invisíveis no meio dos dados. A solução foi migrar a extração para JSON, que lida melhor com essas anomalias.
- **Restrição de Carga:** A API recusa requisições amplas (retornando arrays vazios `[]`). Foi necessário descobrir e aplicar filtros, como `ANO` ou `ANOREFERENCIA`, para conseguir paginar os dados sem sobrecarregar os servidores do TCE-PE.

### 1.3 Identificação Preliminar de Entidades
Possí entidades (métodos) principais para compor o modelo relacional:
* **Despesas** (Empenhos, descrição, liquidações e pagamentos)
* **Receitas** (Arrecadação)
* **Contratos** (Valores fechados e prazos)
* **Fornecedores** (Dados de pessoas físicas e jurídicas credoras)
* **Municípios / Unidades Jurisdicionadas** (Órgãos contratantes)

---

## Divisão de Responsabilidades
Para otimizar o tempo e cobrir todos os requisitos da Fase 01, a equipe dividiu as tarefas da seguinte maneira:
* **Jhonnata Diogo e Emilly Mikaelly:** Responsáveis pela análise prévia dos dados, testes de requisição na API, manipulação dos formatos JSON e documentação dos problemas encontrados.
* **Wellignton Lucas, João Carlos e Mateus Gustavo:** Responsáveis pela elaboração e estruturação dos slides do pitch de apresentação.

---

## Relatório Resumido de Reuniões
Os alinhamentos da equipe ocorreram de forma assíncrona, utilizando mensagens de texto no WhatsApp como principal ferramenta de comunicação. Por elas foram debatidos funções e prazos.

---

##  Subtemas propostos

- **Análise da concentração dos gastos públicos municipais e sua relação com fornecedores.**
	no que o dinheiro público está sendo gasto? está sendo bem distribuído ou há concentração de despesas? 
- **Análise das origens das receitas estaduais e sua relação/impacto nas despesas de suas respectivas origens.**
	de onde vem o dinheiro que o estado/município arrecada? as áreas de  arrecadação estão proporcionalmente ligadas com as áreas de despesas?
- **Sazonalidade e Comportamento de Compras (Evolução de despesas e contratos de acordo com o período do ano, avaliando se há picos de gastos em meses específicos).**
	a época do ano influencia nos gastos públicos? 

## Escolha e Justificativa
O subtema escolhido foi a **"Análise da concentração dos gastos públicos municipais e sua relação com fornecedores" .

**Justificativa:** Consideramos um ótimo tema, já que nele buscamos entender onde o dinheiro público está sendo gasto e podemos conferir se o dinheiro público de um município está sendo democratizado entre várias empresas ou se existe uma dependência (ou monopólio) de um grupo restrito de fornecedores que vencem as licitações mais caras. Além de que permite um bom aproveitamento na disciplina de Banco de Dados, pois permite que o modelo relacional cruze múltiplas tabelas (Despesas - Contratos - Fornecedores). Diferente de análises isoladas de receita.

### Perguntas Analíticas que o Banco Deverá Responder

-  Qual a proporção do valor total empenhado/pago pelo município que está concentrada nos Top 5 fornecedores que mais recebem recursos?
- Existe alguma correlação entre as modalidades de contratação (ex: Inexigibilidade ou Dispensa de Licitação) e a alta recorrência de um mesmo fornecedor?
 - Analisando as áreas de atuação (Secretaria de Educação, Saúde, Obras), quais setores apresentam a maior diversidade de fornecedores e quais apresentam sinais de monopólio corporativo?

