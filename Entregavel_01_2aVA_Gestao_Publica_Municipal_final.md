# Análise da Gestão Pública Municipal

Fundamentos de Banco de Dados — 2026.2  
2ª VA — Entregável 01  
Subtema: Análise da concentração dos gastos públicos municipais e sua relação com fornecedores  
Fonte prevista: Portal de Dados Abertos do Tribunal de Contas do Estado de Pernambuco (TCE-PE)  
Equipe: Mateus Gustavo, Emilly, João Carlos, Jhonnata e Wellington  
Professor: Hidelberg O. Albuquerque

## 1. Alterações e revisão do DER

Na 1ª VA, o modelo conceitual da equipe foi estruturado nas entidades Município, Unidade Gestora, Licitação, Contrato, Despesa e Fornecedor. A conversão SQL disponibilizada para a 2ª VA mantém essas seis entidades. As recomendações feitas pelo professor orientam a revisão a seguir.

| Aspecto | Situação observada | Análise e encaminhamento |
|---|---|---|
| Relacionamento entre Contrato e Despesa | O DER apresentado utiliza Paga; no script SQL, o vínculo é `DESPESA.id_contrato`. | Proposta: trocar o nome do relacionamento para Vincula, por representar associação entre contrato e despesa, não um pagamento efetuado pelo contrato. Aplicação no DER: confirmar. |
| Despesa → Fornecedor e Despesa → Contrato → Fornecedor | O SQL utiliza `id_fornecedor` e `id_contrato` independentemente na despesa. | Definir e implementar uma regra de integridade: havendo contrato associado, o fornecedor da despesa deve ser igual ao fornecedor do contrato. Ainda não garantida pelas FKs atuais. |
| Modalidade de contratação | `LICITACAO.modalidade` existe no modelo. | Confirmar que será preenchida a partir da fonte de licitações/contratações; `MODALIDADE` em dados de despesa pode significar modalidade de aplicação orçamentária, e não procedimento de contratação. |
| Classificação por áreas | `funcao` e `subfuncao` são atributos textuais de `DESPESA`. | Avaliar se Função e Subfunção devem ser entidades de referência, especialmente para análises de setores. Não incluídas no SQL recebido. |
| Programa, Ação e Elemento de Despesa | Ainda não aparecem como entidades ou campos no SQL enviado. | Verificar campos e identificadores da base oficial; incorporar como entidades ou justificar a escolha de não incorporá-las neste entregável. |
| Nomes e atributos | O SQL tem `valor_liquido`; versões anteriores do material mencionavam `valor_liquidado`. | Conferir o significado no TCE-PE e padronizar DER, dicionário, scripts de carga e SQL com um nome e conceito corretos. |

### 1.1 Considerações sobre a revisão

A estrutura apresentada corresponde às seis entidades do modelo inicial. Os pontos referentes à integridade entre despesa, contrato e fornecedor, à classificação dos gastos e às entidades auxiliares foram identificados como possibilidades de aperfeiçoamento. As alterações não presentes no script SQL permanecem como recomendações de evolução do modelo.

## 2. Projeto lógico: modelo relacional

O modelo relacional implementado foi estruturado em seis relações. A representação abaixo apresenta os atributos, as chaves primárias (PK) e as chaves estrangeiras (FK).

```text
MUNICIPIO(
    id_municipio PK, nome, codigo_ibge, codigo_tce
)

UNIDADE_GESTORA(
    id_unidade_gestora PK, nome, id_municipio FK -> MUNICIPIO.id_municipio
)

FORNECEDOR(
    id_fornecedor PK, cnpj_cpf UNIQUE, nome_razao_social
)

LICITACAO(
    id_licitacao PK, codigo_processo, modalidade, ano, situacao,
    id_unidade_gestora FK -> UNIDADE_GESTORA.id_unidade_gestora
)

CONTRATO(
    id_contrato PK, numero_contrato, data_assinatura, valor_contrato,
    id_unidade_gestora FK -> UNIDADE_GESTORA.id_unidade_gestora,
    id_fornecedor FK -> FORNECEDOR.id_fornecedor,
    id_licitacao FK -> LICITACAO.id_licitacao [opcional]
)

DESPESA(
    id_despesa PK, data_empenho, numero_empenho, ano_referencia,
    valor_empenhado, valor_pago, funcao, subfuncao, valor_liquido,
    id_unidade_gestora FK -> UNIDADE_GESTORA.id_unidade_gestora,
    id_fornecedor FK -> FORNECEDOR.id_fornecedor,
    id_contrato FK -> CONTRATO.id_contrato [opcional]
)
```

### 2.1 Relacionamentos implementados pelas chaves estrangeiras

| Relação | Chave estrangeira | Interpretação |
|---|---|---|
| Município — Unidade Gestora | `UNIDADE_GESTORA.id_municipio` | Cada unidade gestora do modelo está associada a um município. |
| Unidade Gestora — Licitação | `LICITACAO.id_unidade_gestora` | Cada licitação está associada a uma unidade gestora. |
| Unidade Gestora — Contrato | `CONTRATO.id_unidade_gestora` | Cada contrato está associado a uma unidade gestora. |
| Unidade Gestora — Despesa | `DESPESA.id_unidade_gestora` | Cada despesa está associada a uma unidade gestora. |
| Fornecedor — Contrato | `CONTRATO.id_fornecedor` | Cada contrato registra um fornecedor. |
| Fornecedor — Despesa | `DESPESA.id_fornecedor` | Cada despesa registra um fornecedor. |
| Licitação — Contrato | `CONTRATO.id_licitacao`, aceita `NULL` | O contrato pode não ter licitação relacionada no modelo. |
| Contrato — Despesa | `DESPESA.id_contrato`, aceita `NULL` | A despesa pode não estar vinculada a contrato. |

### 2.2 Restrições e cuidados importantes

- Os IDs são identificadores do projeto: ainda é preciso estabelecer um mapeamento estável para os códigos presentes nas fontes do TCE-PE. Os identificadores oficiais não devem ser assumidos iguais aos IDs internos.
- As tabelas `CONTRATO` e `DESPESA` podem registrar fornecedores distintos para um mesmo vínculo contratual. As FKs atuais não impedem isso.
- `FORNECEDOR.cnpj_cpf VARCHAR(18) NOT NULL UNIQUE` pode impedir a carga de registros sem CPF/CNPJ ou com documentos mascarados/repetidos; a política de tratamento deve ser definida antes da importação.
- `MUNICIPIO.codigo_ibge`, `MUNICIPIO.codigo_tce` e `LICITACAO.codigo_processo` não possuem restrição `UNIQUE` no SQL apresentado. Não atribuir unicidade a esses campos sem evidência e regra implementada.
- A equivalência entre modalidade de aplicação da despesa e modalidade de contratação não deve ser assumida.


## 3. Dicionário de Dados real — proposta física no PostgreSQL

As tabelas a seguir apresentam o dicionário de dados do esquema físico utilizado no PostgreSQL, incluindo os atributos, os tipos SQL e as restrições declaradas. Os campos internos `id_*` são identificadores adotados no projeto e não devem ser confundidos com os códigos da fonte do TCE-PE.

Convenções: `PK` = chave primária; `FK` = chave estrangeira; `NULL permitido` = coluna não declarada como `NOT NULL` no script. Em PostgreSQL, a PK implica `NOT NULL`. Nenhuma coluna tem `DEFAULT` declarado no SQL encaminhado.


### 3.1 MUNICIPIO

| Atributo | Tipo SQL | Restrições declaradas | Descrição / observação |
|---|---|---|---|
| `id_municipio` | `INTEGER` | PK, NOT NULL (implícito) | Identificador interno do município. |
| `nome` | `VARCHAR(100)` | NOT NULL | Nome do município. |
| `codigo_ibge` | `INTEGER` | NULL permitido | Código IBGE informado na fonte, sujeito a validação. |
| `codigo_tce` | `INTEGER` | NULL permitido | Código do município no TCE-PE, sujeito a validação. |


### 3.2 UNIDADE_GESTORA

| Atributo | Tipo SQL | Restrições declaradas | Descrição / observação |
|---|---|---|---|
| `id_unidade_gestora` | `INTEGER` | PK, NOT NULL (implícito) | Identificador interno da unidade gestora. |
| `nome` | `VARCHAR(100)` | NOT NULL | Nome da unidade gestora. |
| `id_municipio` | `INTEGER` | FK → MUNICIPIO(id_municipio), NOT NULL | Município a que a unidade gestora está vinculada. |


### 3.3 FORNECEDOR

| Atributo | Tipo SQL | Restrições declaradas | Descrição / observação |
|---|---|---|---|
| `id_fornecedor` | `INTEGER` | PK, NOT NULL (implícito) | Identificador interno do fornecedor. |
| `cnpj_cpf` | `VARCHAR(18)` | NOT NULL, UNIQUE | Documento do fornecedor; requer tratamento para documentos ausentes/mascarados. |
| `nome_razao_social` | `VARCHAR(150)` | NOT NULL | Nome ou razão social. |


### 3.4 LICITACAO

| Atributo | Tipo SQL | Restrições declaradas | Descrição / observação |
|---|---|---|---|
| `id_licitacao` | `INTEGER` | PK, NOT NULL (implícito) | Identificador interno da licitação. |
| `codigo_processo` | `VARCHAR(50)` | NOT NULL | Código do processo, que pode depender também de ano/unidade para identificação externa. |
| `modalidade` | `VARCHAR(50)` | NULL permitido | Modalidade ou forma de contratação; deve vir de fonte compatível de licitações. |
| `ano` | `INTEGER` | NULL permitido | Ano do processo licitatório. |
| `situacao` | `VARCHAR(50)` | NULL permitido | Situação do processo licitatório. |
| `id_unidade_gestora` | `INTEGER` | FK → UNIDADE_GESTORA(id_unidade_gestora), NOT NULL | Unidade gestora responsável. |


### 3.5 CONTRATO

| Atributo | Tipo SQL | Restrições declaradas | Descrição / observação |
|---|---|---|---|
| `id_contrato` | `INTEGER` | PK, NOT NULL (implícito) | Identificador interno do contrato. |
| `numero_contrato` | `VARCHAR(50)` | NOT NULL | Número do contrato. |
| `data_assinatura` | `DATE` | NULL permitido | Data de assinatura: disponibilidade na fonte ainda precisa ser confirmada. |
| `valor_contrato` | `NUMERIC(15,2)` | NULL permitido | Valor monetário do contrato. |
| `id_unidade_gestora` | `INTEGER` | FK → UNIDADE_GESTORA(id_unidade_gestora), NOT NULL | Unidade gestora do contrato. |
| `id_fornecedor` | `INTEGER` | FK → FORNECEDOR(id_fornecedor), NOT NULL | Fornecedor associado ao contrato. |
| `id_licitacao` | `INTEGER` | FK → LICITACAO(id_licitacao), NULL permitido | Licitação vinculada, quando houver. |


### 3.6 DESPESA

| Atributo | Tipo SQL | Restrições declaradas | Descrição / observação |
|---|---|---|---|
| `id_despesa` | `INTEGER` | PK, NOT NULL (implícito) | Identificador interno da despesa. |
| `data_empenho` | `DATE` | NULL permitido | Data de emissão do empenho. |
| `numero_empenho` | `VARCHAR(50)` | NULL permitido | Número do empenho; pode exigir ano/unidade para identificação externa. |
| `ano_referencia` | `INTEGER` | NULL permitido | Exercício de referência da despesa. |
| `valor_empenhado` | `NUMERIC(15,2)` | NULL permitido | Valor empenhado. |
| `valor_pago` | `NUMERIC(15,2)` | NULL permitido | Valor pago ao credor. |
| `funcao` | `VARCHAR(100)` | NULL permitido | Classificação funcional da despesa; possível entidade de referência. |
| `subfuncao` | `VARCHAR(100)` | NULL permitido | Classificação de subfunção; possível entidade de referência. |
| `valor_liquido` | `NUMERIC(15,2)` | NULL permitido | Campo declarado no SQL como “valor_liquido”; confirmar semântica e correspondência com a fonte. |
| `id_unidade_gestora` | `INTEGER` | FK → UNIDADE_GESTORA(id_unidade_gestora), NOT NULL | Unidade gestora que registra a despesa. |
| `id_fornecedor` | `INTEGER` | FK → FORNECEDOR(id_fornecedor), NOT NULL | Fornecedor indicado como destinatário da despesa. |
| `id_contrato` | `INTEGER` | FK → CONTRATO(id_contrato), NULL permitido | Contrato associado, quando houver. |


## 4. Análise de normalização (1FN, 2FN e 3FN)

A avaliação abaixo considera o modelo relacional do item 2, e não dados ainda não conferidos. As formas normais dependem de dependências funcionais e regras de negócio, além da sintaxe `CREATE TABLE`. Não basta ter PK e FK para provar automaticamente a 3FN.

### 4.1 Critérios

- 1FN: cada atributo deve armazenar valores atômicos, sem listas ou conjuntos repetidos em uma mesma célula.
- 2FN: a relação deve estar na 1FN e não ter atributos não-chave dependentes de apenas parte de uma chave candidata composta.
- 3FN: a relação deve estar na 2FN e não conter dependências transitivas indevidas de atributos não-chave em relação às chaves candidatas.

### 4.2 Avaliação por relação

| Relação | 1FN | 2FN | 3FN / grau informado no estado atual | Justificativa e pendências |
|---|---|---|---|---|
| `MUNICIPIO` | Estruturalmente compatível | Estruturalmente compatível | 3FN preliminar, a validar | Atributos simples associados a `id_municipio`. É necessário verificar se códigos oficiais formam chaves candidatas e se criam dependências adicionais. |
| `UNIDADE_GESTORA` | Estruturalmente compatível | Estruturalmente compatível | 3FN preliminar, a validar | O nome e o vínculo municipal dependem do identificador da unidade no projeto. Para múltiplos exercícios, verificar se o identificador da fonte exige ano na chave. |
| `FORNECEDOR` | Estruturalmente compatível | Estruturalmente compatível | 3FN preliminar, a validar | Nome e documento são atributos simples. A unicidade real de `cnpj_cpf`, principalmente com mascaramento, precisa ser investigada antes da carga. |
| `LICITACAO` | Estruturalmente compatível | Estruturalmente compatível | 3FN preliminar, a validar | Os atributos são vinculados a `id_licitacao`. Verificar se a identificação do processo exige combinação de `codigo_processo`, ano e unidade gestora. |
| `CONTRATO` | Estruturalmente compatível | Estruturalmente compatível | 3FN preliminar, a validar | Atributos do contrato e referências para outras tabelas. É necessária a conferência das regras de associação à licitação e das chaves externas na base real. |
| `DESPESA` | Estruturalmente compatível | Estruturalmente compatível | 2FN demonstrável sob as hipóteses atuais; 3FN pendente de validação | É preciso analisar dependências entre códigos e descrições de `funcao`/`subfuncao` e outras classificações orçamentárias; avaliar tabelas de referência. |

Leitura do grau: as seis tabelas têm PKs simples no SQL apresentado, de modo que não há dependência *parcial da PK*; isso não elimina a necessidade de examinar outras chaves candidatas. Assim, a 2FN é a conclusão preliminar mais segura. A 3FN das cinco primeiras tabelas é plausível sob as dependências de negócio assumidas, mas ainda não foi verificada na origem; na tabela `DESPESA`, a necessidade de tratar classificações orçamentárias torna essa validação especialmente importante.

### 4.3 Ajustes que podem ser necessários para a 3FN e a qualidade do modelo

- Analisar se `FUNCAO` e `SUBFUNCAO` devem ser tabelas próprias, referenciadas por códigos, em vez de descrições repetidas em `DESPESA`.
- Verificar se `PROGRAMA`, `ACAO` e `ELEMENTO_DESPESA` possuem identificadores oficiais e relacionamentos independentes que justifiquem tabelas específicas.
- Confirmar possíveis chaves naturais compostas envolvendo unidade gestora, exercício, número de processo ou número de empenho.
- Separar normalização de integridade referencial: a restrição para que a despesa e o contrato compartilhem o mesmo fornecedor é uma regra de consistência entre registros, não uma prova de 3FN.


## 5. Scripts SQL de criação das tabelas

O código a seguir foi utilizado para criar as seis tabelas no PostgreSQL, com chaves primárias, chaves estrangeiras e restrições básicas. A criação das tabelas foi verificada no pgAdmin. A estrutura apresentada corresponde à versão SQL existente, sem as entidades auxiliares e sem uma restrição específica para a correspondência entre os fornecedores de contrato e despesa.


```sql
CREATE TABLE MUNICIPIO (
    id_municipio INTEGER PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    codigo_ibge INTEGER,
    codigo_tce INTEGER
);

CREATE TABLE UNIDADE_GESTORA (
    id_unidade_gestora INTEGER PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    id_municipio INTEGER NOT NULL,
    FOREIGN KEY (id_municipio) REFERENCES MUNICIPIO(id_municipio)
);

CREATE TABLE FORNECEDOR (
    id_fornecedor INTEGER PRIMARY KEY,
    cnpj_cpf VARCHAR(18) NOT NULL UNIQUE,
    nome_razao_social VARCHAR(150) NOT NULL
);

CREATE TABLE LICITACAO (
    id_licitacao INTEGER PRIMARY KEY,
    codigo_processo VARCHAR(50) NOT NULL,
    modalidade VARCHAR(50),
    ano INTEGER,
    situacao VARCHAR(50),
    id_unidade_gestora INTEGER NOT NULL,          -- Realiza (1,1)
    FOREIGN KEY (id_unidade_gestora) REFERENCES UNIDADE_GESTORA(id_unidade_gestora)
);

CREATE TABLE CONTRATO (
    id_contrato INTEGER PRIMARY KEY,
    numero_contrato VARCHAR(50) NOT NULL,
    data_assinatura DATE,
    valor_contrato NUMERIC(15,2),
    id_unidade_gestora INTEGER NOT NULL,          -- Firma (1,1)
    id_fornecedor INTEGER NOT NULL,               -- Assina (1,1)
    id_licitacao INTEGER,                         -- Origina (0,1): pode ser nulo
    FOREIGN KEY (id_unidade_gestora) REFERENCES UNIDADE_GESTORA(id_unidade_gestora),
    FOREIGN KEY (id_fornecedor) REFERENCES FORNECEDOR(id_fornecedor),
    FOREIGN KEY (id_licitacao) REFERENCES LICITACAO(id_licitacao)
);

CREATE TABLE DESPESA (
    id_despesa INTEGER PRIMARY KEY,
    data_empenho DATE,
    numero_empenho VARCHAR(50),
    ano_referencia INTEGER,
    valor_empenhado NUMERIC(15,2),
    valor_pago NUMERIC(15,2),
    funcao VARCHAR(100),
    subfuncao VARCHAR(100),
    valor_liquido NUMERIC(15,2),
    id_unidade_gestora INTEGER NOT NULL,          -- Executa (1,1)
    id_fornecedor INTEGER NOT NULL,               -- Recebe (1,1)
    id_contrato INTEGER,                          -- Paga (0,1): pode ser nulo
    FOREIGN KEY (id_unidade_gestora) REFERENCES UNIDADE_GESTORA(id_unidade_gestora),
    FOREIGN KEY (id_fornecedor) REFERENCES FORNECEDOR(id_fornecedor),
    FOREIGN KEY (id_contrato) REFERENCES CONTRATO(id_contrato)
);
```

### 5.1 Script de extração, transformação e carga de dados

Foi desenvolvido um script de migração em Python, utilizando as bibliotecas Pandas e SQLAlchemy, com o objetivo de extrair registros da base TomeConta no SQL Server, tratá-los e carregá-los no PostgreSQL. O recorte previsto no script contempla licitações, contratos e despesas a partir de 2018; o cadastro de municípios e de unidades gestoras não utiliza o mesmo filtro de exercício.

O processo proposto contempla as seis tabelas do modelo relacional: `municipio`, `unidade_gestora`, `licitacao`, `fornecedor`, `contrato` e `despesa`. Entre os tratamentos programados estão a remoção de duplicidades por identificador, a limpeza de caracteres de CPF/CNPJ, o preenchimento de nomes ausentes, a seleção de registros com referências existentes e a carga de despesas em lotes.

A implementação do script ainda requer ajustes antes de sua execução no esquema SQL apresentado: o banco de destino informado na conexão é diferente do banco criado para o projeto, os identificadores de fornecedor e despesa são tratados como texto no processo de carga e como `INTEGER` nas tabelas, e a associação de despesas a contratos é mantida nula por ausência de vínculo direto na fonte utilizada. Também precisam ser conferidos os nomes e tipos dos campos de origem, a correspondência entre unidade gestora e município, e o tratamento de documentos pessoais incompletos ou mascarados. Por isso, a existência do código não comprova, isoladamente, que a migração tenha sido concluída.

O script deve ser armazenado separadamente no repositório, sem credenciais de acesso gravadas no código. A confirmação da importação depende de testes de execução e de contagens de registros no PostgreSQL.

## 6. Nome e localização do dump do banco de dados

As seis tabelas do banco `gestao_publica_municipal` foram criadas com sucesso no PostgreSQL. Entretanto, a importação dos dados reais ainda não foi confirmada como concluída: há dificuldades de compatibilidade entre o script de migração, os identificadores e os arquivos originais do TCE-PE. Assim, o dump do banco populado permanece pendente de geração e disponibilização no repositório. O nome e a localização do arquivo `.sql` deverão ser registrados nesta seção após sua efetiva criação.
