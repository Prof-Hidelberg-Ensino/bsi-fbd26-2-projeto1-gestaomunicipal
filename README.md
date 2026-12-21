<!-- Revisar campos [PENDÊNCIA] antes de publicar. Base: README público anterior e modelo docente. -->
<div align="center">

# Análise da Gestão Pública Municipal — TCE-PE

**Gastos municipais, concentração de pagamentos e recorrência de fornecedores.**

![Projeto](https://img.shields.io/badge/Projeto-Acadêmico-2563eb?style=flat-square)
![Semestre](https://img.shields.io/badge/Semestre-2026.2-64748b?style=flat-square)
![Status](https://img.shields.io/badge/Status-A_validar-orange?style=flat-square)

**Fundamentos de Bancos de Dados — FBD · Equipe 01**  
Bacharelado em Sistemas de Informação — UFRPE/UAST  
Professor: [Prof. Hidelberg O. Albuquerque](https://github.com/Prof-Hidelberg-Ensino)

[Visão geral](#visão-geral) • [Resultados](#resultados) • [Materiais](#materiais) • [Documentação](#documentação-e-apresentações) • [Execução](#como-executar) • [Equipe](#equipe) • [Licenciamento](#licença-e-distribuição)
</div>

---

## Visão geral

Gastos municipais, concentração de pagamentos e recorrência de fornecedores. Projeto acadêmico com dados públicos, voltado à organização relacional e à exploração de informações do domínio.

### Objetivos

- Investigar a concentração de pagamentos identificados, a recorrência de contratados e a diversidade de favorecidos por função orçamentária.
- Documentar o modelo de dados e os procedimentos de tratamento.
- Disponibilizar os resultados e materiais acadêmicos para consulta, respeitando as condições de uso dos dados.

## Resultados

Indicadores documentados pela equipe no README anterior (não auditados independentemente).

<div align="center">
<table>
  <tr>
    <td align="center" width="200"><h3>🗃️</h3><h2>8.854.384</h2>Despesas</td>
    <td align="center" width="200"><h3>📋</h3><h2>185</h2>Municípios</td>
    <td align="center" width="200"><h3>📊</h3><h2>6</h2>Tabelas</td>
  </tr>
</table>
</div>

> [!NOTE]
> Este projeto foi desenvolvido para fins acadêmicos e possui caráter experimental.

## Materiais

### Fontes de dados

| Fonte / responsável | Cobertura | Acesso | Condições |
|---|---|---|---|
| TCE-PE / TomeConta | Despesas 2018–2024; 185 municípios; comparação exploratória de cinco cidades. | [Portal oficial](https://www.tcepe.tc.br/) | [PENDÊNCIA: condições específicas e data de extração] |

> [!IMPORTANT]
> Os dados utilizados estão sujeitos às condições de uso e distribuição estabelecidas pelas fontes originais.

### Ferramentas

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-336791?style=flat-square)
![HTML](https://img.shields.io/badge/HTML-E34F26?style=flat-square&logo=html5&logoColor=white)

## Documentação e apresentações

| Material | Acesso |
|---|---|
| DER | [Acessar](docs/modelagem/DER_ATUAL.png) |
| Dicionário | [Acessar](docs/modelagem/DICIONARIO_DE_DADOS.md) |
| Relatório analítico | [Acessar](docs/entregas/RELATORIO_DAS_3_PERGUNTAS.md) |
| Validação | [Acessar](docs/entregas/VALIDACAO_DOS_RESULTADOS.md) |
| Dashboard | [Acessar](dashboard/index.html) |
| Entregável | [Acessar](docs/entregas/Entregavel_01_2aVA_Gestao_Publica_Municipal_final.md) |
| Restauração | [Acessar](docs/GUIA_RESTAURACAO_BACKUP.md) |
| Segurança | [Acessar](docs/SEGURANCA_ANTES_DE_PUBLICAR.md) |
| ETL | [Acessar](etl/README.md) |
| Outros slides / vídeo da etapa 2 (se não listado acima) | [PENDÊNCIA: conferir com a equipe] |

## Estrutura do repositório

<!-- Estrutura observada ou declarada no README anterior; confirmar itens pendentes. -->

```text
.
├── data/             # amostra da pré-análise (CSV)
├── dashboard/        # index.html (HTML estático)
├── docs/
│   ├── entregas/     # entregáveis (1ª e 2ª VA), relatório das 3 perguntas e validação
│   ├── modelagem/    # DER_ATUAL, dicionário de dados vigente e normalização
│   ├── apresentacoes/# links de apresentação/vídeo
│   ├── historico/    # README original, PDFs, DERs e dicionários antigos (historico/modelagem)
│   └── *.md          # guias técnicos: ETL e proveniência, restauração, segurança
├── etl/              # scripts locais de extração/preparo
├── resultados/       # CSVs agregados das 3 perguntas
├── scripts/          # protótipos históricos (ExtrairDados.py, MigraDados.py)
├── sql/
├── LICENSE.md
├── MUDANCAS_REORGANIZACAO.md
└── README.md
```

## Como executar

```bash
git clone https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto1-gestaomunicipal.git
cd bsi-fbd26-2-projeto1-gestaomunicipal
```


Abra dashboard/index.html no navegador (recursos externos podem exigir internet). Para restaurar o PostgreSQL, siga o guia de restauração; dump restrito, fora do GitHub.

> [!TIP]
> Consulte os materiais técnicos para detalhes de carga e configuração. Não utilize credenciais reais em arquivos versionados.

## Limitações e desafios

47,6% das despesas não têm favorecido identificado; não há vínculo direto despesa–contrato. A 3FN e a restauração independente não foram integralmente comprovadas.

## Equipe

<!-- Avatares opcionais: confirmar concordância; preencher perfis e nomes sem inventar. -->
<table>
  <tr>
    <td align="center" width="180"><strong>Mateus Gustavo</strong><br><sub>[PENDÊNCIA: contribuição]</sub><br>[PENDÊNCIA: GitHub] · [PENDÊNCIA: LinkedIn]</td>
    <td align="center" width="180"><strong>Emilly</strong><br><sub>[PENDÊNCIA: contribuição]</sub><br>[PENDÊNCIA: GitHub] · [PENDÊNCIA: LinkedIn]</td>
    <td align="center" width="180"><strong>João Carlos</strong><br><sub>[PENDÊNCIA: contribuição]</sub><br>[PENDÊNCIA: GitHub] · [PENDÊNCIA: LinkedIn]</td>
  </tr>
  <tr>
    <td align="center" width="180"><strong>Jhonnata</strong><br><sub>[PENDÊNCIA: contribuição]</sub><br>[PENDÊNCIA: GitHub] · [PENDÊNCIA: LinkedIn]</td>
    <td align="center" width="180"><strong>Wellington</strong><br><sub>[PENDÊNCIA: contribuição]</sub><br>[PENDÊNCIA: GitHub] · [PENDÊNCIA: LinkedIn]</td>
  </tr>
</table>

## Licença e distribuição

[![Licença](https://img.shields.io/badge/Licença-CC_BY--NC_4.0-lightgrey?style=flat-square&logo=creativecommons)](https://creativecommons.org/licenses/by-nc/4.0/deed.pt-br)

Todos os itens deste repositório — código-fonte, scripts, dados tratados, resultados, documentação e demais artefatos — são licenciados sob **Creative Commons Atribuição-NãoComercial 4.0 Internacional (CC BY-NC 4.0)**, com atribuição de autoria. Texto completo em [LICENSE.md](LICENSE.md).

> [!IMPORTANT]
> Dados e materiais de terceiros permanecem sujeitos às condições de suas respectivas fontes.

## Como citar

Mateus Gustavo; Emilly; João Carlos; Jhonnata; Wellington. **Análise da Gestão Pública Municipal — TCE-PE**. Projeto acadêmico de Fundamentos de Bancos de Dados, sob orientação do Prof. Hidelberg O. Albuquerque. UFRPE/UAST, 2026. [PENDÊNCIA: conferir nomes completos].

---
<div align="center">
<sub>Projeto acadêmico desenvolvido no âmbito das atividades de ensino.</sub>
</div>
