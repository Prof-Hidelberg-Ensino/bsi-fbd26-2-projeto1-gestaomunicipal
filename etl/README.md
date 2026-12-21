# Scripts do ETL utilizados no preparo dos CSVs municipais

Estes scripts foram preservados como **código de processamento local** da etapa 2018–2024 e disponibilizados para revisão. Eles operam sobre os XMLs e CSVs originais, que **não estão neste repositório**. Os caminhos nos próprios scripts foram escritos para o layout local `ProjetoFBD/<fonte>/Backup/TomeConta/...`. **Não execute os scripts diretamente da pasta `etl/` sem ajustar esses caminhos** e assegurar cópias dos dados.

| Script | Finalidade e observação |
|---|---|
| `extrair_fornecedores_tce_corrigido.py` | Amostra do cadastro `SCA_Pessoa.xml`; não é a carga integral de fornecedores |
| `extrair_licitacoes_municipais_2018.py` | Extração do primeiro ano de licitações |
| `extrair_licitacoes_municipais_por_ano.py` | Extração de anos seguintes e checagens de duplicidade |
| `extrair_licitacoes_municipais_xml_corrigido_v2.py` | Alternativa com correções de codificação/entidades XML |
| `extrair_contratos_municipais_2018_2025.py` | Contratos e fornecedores novos |
| `extrair_despesas_municipais_2018_a_2025_v2.py` | Despesas municipais por ano, fornecedores novos e conflitos |
| `reintegrar_despesas_auditadas.py` | Reconcilia gastos com `ID_EMPENHO` igual em diferentes UGs (2018, 2019, 2021, 2022) |
| `validar_fornecedores_e_vinculos_despesas.py` | Confere IDs e vínculos dos CSVs antes da carga |
| `verificar_sobreposicao_despesas.py` | Auditoria de sobreposição em despesas |

**Limites de reprodução:** a extração completa requer XMLs oficiais, arquivos-base de UGs/municípios, ordenação adequada das etapas, armazenamento disponível, e importação manual em PostgreSQL. Há diferentes versões de scripts, e alguns contêm instruções que remetem aos caminhos de origem do projeto local. Os CSVs reconciliados e o dump são as evidências principais da carga concluída; **a execução do pipeline desde XML bruto não foi refeita nesta revisão**.

Nenhuma credencial de banco deve ficar em arquivos versionados. Os scripts históricos que estavam na raiz (agora em scripts/: `scripts/ExtrairDados.py` e `scripts/MigraDados.py`) <!-- [ALTERADO 2026-12 reorganização: caminho] --> são protótipos antigos, com senhas removidas na versão de atualização.
