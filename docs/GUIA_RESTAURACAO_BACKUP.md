# Guia de compartilhamento e restauração do banco PostgreSQL

Projeto: Gestão Pública Municipal (TCE-PE) — versão de análise 2018–2024.

## O que o arquivo de backup contém

O arquivo `gestao_publica_municipal_backup.sql` foi exportado pelo pgAdmin em formato **Plain**. Ele deve conter instruções SQL para recriar a estrutura das tabelas, os vínculos, a sequência/identidade e os registros que existiam quando a exportação foi feita. O backup NÃO é um arquivo de dashboard nem um banco que aparece automaticamente no pgAdmin após o download.

**Aviso:** sua restauração ainda não foi testada em outro banco. O arquivo foi visto no Explorador de Arquivos com tamanho aproximado de 969.009 KB (946 MiB). O tamanho não comprova a integridade do conteúdo.

## Para compartilhar

1. Localizar o arquivo `gestao_publica_municipal_backup.sql` no computador de origem.
2. Opcional: compactá-lo em ZIP/7z para facilitar transferência; não alterar o `.sql` original.
3. Enviar pelo Google Drive/OneDrive/outro serviço que aceite arquivo grande; conceder acesso restrito somente aos colegas que precisam dos dados.
4. Evitar subir o `.sql` diretamente no repositório GitHub: tem aproximadamente 946 MiB, acima do limite de 100 MB por arquivo usado em commits normais.
5. O arquivo pode conter identificadores pessoais de fornecedores. Não tornar público sem revisar privacidade e os requisitos acadêmicos aplicáveis. Nunca compartilhar a senha do usuário `postgres`.

## Para outro integrante recuperar o banco no Windows

**Pré-requisitos:** PostgreSQL instalado (idealmente mesma versão ou versão compatível, de preferência igual/mais recente que a de origem), espaço em disco e permissão para criar um banco. O pgAdmin é apenas a interface administrativa.

1. Na instância PostgreSQL de destino, criar um **banco novo e vazio** com o nome `gestao_publica_municipal`. Pelo Query Tool conectado ao banco `postgres` administrativo, executar:

   ```sql
   CREATE DATABASE gestao_publica_municipal;
   ```

   Não execute esse comando se esse banco já existir. Se tiver um banco com esse nome, use um nome novo para a restauração de teste ou combine com o grupo antes de substituir qualquer dado.

2. Abrir o **Prompt de Comando** e executar o comando abaixo, substituindo `C:\CAMINHO\...` pela localização real do arquivo baixado:

   ```bat
   psql -X -v ON_ERROR_STOP=1 -h localhost -p 5432 -U postgres -d gestao_publica_municipal -f "C:\CAMINHO\gestao_publica_municipal_backup.sql"
   ```

   Se o Windows disser `psql não é reconhecido`, usar o caminho completo para `psql.exe` na pasta `C:\Program Files\PostgreSQL\<VERSAO>\bin\psql.exe`, entre aspas. Será solicitada a senha do usuário **postgres daquela instalação**; não é necessário conhecer a senha de quem criou o backup.

3. Após a execução terminar sem erros, abrir o pgAdmin, atualizar (Refresh) a árvore da instância de destino e expandir **Databases → gestao_publica_municipal → Schemas → public → Tables**.

4. Conferir as seis tabelas e as contagens:

   ```sql
   SELECT 'municipio' AS tabela, COUNT(*) FROM public.municipio
   UNION ALL SELECT 'unidade_gestora', COUNT(*) FROM public.unidade_gestora
   UNION ALL SELECT 'fornecedor', COUNT(*) FROM public.fornecedor
   UNION ALL SELECT 'licitacao', COUNT(*) FROM public.licitacao
   UNION ALL SELECT 'contrato', COUNT(*) FROM public.contrato
   UNION ALL SELECT 'despesa', COUNT(*) FROM public.despesa;
   ```

   Contagens esperadas do banco exportado:

   | Tabela | Registros |
   |---|---:|
   | municipio | 185 |
   | unidade_gestora | 1.496 |
   | fornecedor | 97.374 |
   | licitacao | 173.440 |
   | contrato | 162.362 |
   | despesa | 8.854.384 |

**Importante:** restaurar o formato **Plain** com `psql`, não com `pg_restore` (que é usado para formatos Custom/Directory/Tar). Não importar esse arquivo pelo assistente CSV e não executar todo o `.sql` de quase 1 GB no editor Query Tool. O banco pode ocupar mais espaço que o arquivo durante a restauração.

## Observações sobre escopo

- A tabela `despesa` cobre 2018–2024; as tabelas de licitações e contratos incluem registros de 2025. Filtrar os anos nas consultas analíticas.
- Quase metade das despesas está sem fornecedor identificado; nenhuma foi vinculada diretamente a contrato. As limitações estão documentadas no pacote técnico.
