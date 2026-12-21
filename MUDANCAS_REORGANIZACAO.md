# Mudanças da reorganização (2026-12)

## (a) Movimentações (origem → destino), via `git mv`
| Origem | Destino |
|---|---|
| README.md (antigo) | docs/historico/README-original.md |
| Entregavel_01_2aVA_Gestao_Publica_Municipal_final.md | docs/entregas/ |
| Entregável 01.md | docs/entregas/ |
| markdown1.md | docs/entregas/ |
| Análise da Gestão Pública Municipal Fase 2.pdf | docs/entregas/ |
| Análise da Gestão Pública Municipal (1).pdf | docs/historico/ (destino ambíguo, ver c) |
| LEIA_PRIMEIRO_COMO_SUBIR.md | docs/historico/ |
| DER_BR_MODELO.png, DER_BR_MODELO_VERSÃO_2.0.png | docs/modelagem/ |
| Modelo relacional.pdf, dicionario de dados v1.0.pdf, v1.1.pdf | docs/modelagem/ |
| Apresentação.txt, Link para a apresentação | docs/apresentacoes/ |
| Amostra dados extraídos na pré-análise | data/amostra_dados_pre_analise.csv (renomeado, ganhou extensão .csv) |
| ExtrairDados.py, MigraDados.py | scripts/ |

Novo: README.md (fonte: novo README fornecido), este arquivo. Preservados sem mudança de lugar: docs/ (md e DER_ATUAL), etl/, sql/, resultados/, dashboard/, .gitignore.

## (b) Edições de conteúdo
- README.md: novo; link do entregável e árvore "Estrutura do repositório" ajustados; caminhos dos scripts para scripts/. Marcadores [PENDÊNCIA]/[LICENÇA ESCOLHIDA PELA EQUIPE] mantidos.
- docs/entregas/Entregavel_01_2aVA_...final.md: links relativos corrigidos (../ e ../../) por causa da nova pasta; menções a scripts/; comentário [ALTERADO].
- scripts/ExtrairDados.py e MigraDados.py: apenas prefixo `[ALTERADO ...]` na docstring (sem mudança de lógica).
- etl/README.md e docs/SEGURANCA_ANTES_DE_PUBLICAR.md: texto aponta scripts/ como novo local.
- docs/historico/LEIA_PRIMEIRO_COMO_SUBIR.md: comentário no topo. Seus links (e os de README-original.md) refletem a estrutura antiga e ficam quebrados de propósito (documento histórico).

## (c) Dúvidas para o professor/equipe
- "Análise da Gestão Pública Municipal (1).pdf": fase (1ª VA?) incerta; deixado em docs/historico/.
- DERs/dicionários PDF antigos foram para docs/modelagem/; talvez devessem ir a historico por estarem superados por docs/DER_ATUAL e DICIONARIO_DE_DADOS.md.
- Arquivos *.md vigentes seguem em docs/ (raiz), não em subpastas, para preservar links.
- Licença de código e LICENSES/: pendentes (não criados). Links de slides/vídeo da etapa 2 e nomes completos/perfis: pendentes.
- docs/apresentacoes/ contém 2 links do YouTube (dois arquivos .txt sem extensão e sem quebra de linha); confirmar qual é qual.

## (d) Alertas de segurança
- Segundo docs/SEGURANCA_ANTES_DE_PUBLICAR.md, há senhas antigas em commits antigos (ExtrairDados.py, MigraDados.py); versões atuais leem variáveis de ambiente. Revogar/trocar credenciais e revisar histórico antes de tornar público. Nada foi alterado.
- data/amostra_dados_pre_analise.csv: 1000 linhas com coluna CPF_CNPJ (possíveis dados pessoais de pessoas físicas, dados públicos do TCE-PE); avaliar publicação.
- Dump (~1 GB) não está no repositório; manter restrito. .gitignore não foi alterado.


## (e) Segunda rodada (decisões do professor, 2026-12)
| Origem | Destino |
|---|---|
| docs/modelagem/* (DER_BR_MODELO*.png, Modelo relacional.pdf, dicionario de dados v1.0/v1.1.pdf) | docs/historico/modelagem/ (superados pelo DER_ATUAL e dicionário vigente) |
| docs/DER_ATUAL.{mmd,png,svg}, DICIONARIO_DE_DADOS.md, NORMALIZACAO_E_RECOMENDACOES.md | docs/modelagem/ |
| docs/RELATORIO_DAS_3_PERGUNTAS.md, VALIDACAO_DOS_RESULTADOS.md | docs/entregas/ |

Permanecem em docs/: ETL_E_PROVENIENCIA.md, GUIA_RESTAURACAO_BACKUP.md, SEGURANCA_ANTES_DE_PUBLICAR.md (guias técnicos; sem subpasta padrão).
Links corrigidos em: README.md, docs/entregas/Entregavel_01_2aVA_..._final.md, docs/modelagem/NORMALIZACAO_E_RECOMENDACOES.md (../../sql/). Links em docs/historico/ ficam como estavam (históricos).
Decisões: amostra com CPF_CNPJ mantida e apenas sinalizada; vídeos em docs/apresentacoes/ seguem sem identificação (pendência da equipe).

## (z) Licença (decisão do professor, 2026-12)
- Adotada a CC BY-NC 4.0 para TODOS os itens (código e demais artefatos), a partir de `modelo_LICENSE.md` adaptado (o modelo previa MIT para o código; substituída pela CC BY-NC 4.0).
- Novo `LICENSE.md` na raiz; seção "Licença e distribuição" do README reescrita; marcadores `[LICENÇA ESCOLHIDA PELA EQUIPE]` e `[PENDÊNCIA: adicionar pasta LICENSES]` resolvidos. Pasta `LICENSES/` não é necessária.

## (zz) Pendências do README resolvidas (decisão do professor, 2026-12)
- Equipe: nomes, GitHub, LinkedIn e fotos (avatar público do GitHub) preenchidos a partir de `equipes.md`; contribuições mantidas apenas onde já constavam no README anterior (demais omitidas). Seção "Como citar" atualizada com os nomes da equipe.
- Removidos: badge "Status" (A validar/Em desenvolvimento), linha "Outros slides / vídeo da etapa 2", comentários de revisão e marcadores `[PENDÊNCIA: ...]`. Condições da fonte e data de extração: `NI` (não informado).
- Os alunos não farão novas modificações; os demais itens "pendentes" deste arquivo (seções c/d/e) permanecem apenas como registro histórico.
