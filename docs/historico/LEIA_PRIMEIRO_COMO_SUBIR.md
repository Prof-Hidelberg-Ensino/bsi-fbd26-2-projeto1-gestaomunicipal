<!-- [ALTERADO 2026-12 reorganização: arquivo movido para docs/historico/; instruções referem-se à estrutura ANTIGA (raiz plana) -->
# COMO APLICAR O PACOTE NO GITHUB — SEM APAGAR O HISTÓRICO DO PROJETO

## O que está pronto

Este ZIP contém **arquivos novos ou substitutos** para o projeto. Não contém o dump de quase 1 GB, nem slides/vídeo. O HTML usa os três CSVs **já calculados** e não precisa de PostgreSQL ligado para visualizar os resultados agregados, mas usa bibliotecas externas para exibição completa.

## Passo a passo seguro

1. Extraia este ZIP no computador. **Não envie apenas o ZIP como se fosse o conteúdo do repositório**.
2. **Antes de abrir o GitHub ao público**, leia `docs/SEGURANCA_ANTES_DE_PUBLICAR.md`. Existem senhas em commits antigos: os arquivos corrigidos **não apagam segredos do histórico**. As senhas antigas devem ser trocadas/revogadas.
3. Faça uma cópia do repositório/branch para preservar o trabalho da equipe.
4. No GitHub privado, substitua na **raiz**: `ExtrairDados.py`, `MigraDados.py` e `Entregavel_01_2aVA_Gestao_Publica_Municipal_final.md`; acrescente `README.md` e `.gitignore`.
5. Crie as pastas `docs/`, `sql/`, `resultados/`, `dashboard/` com os respectivos arquivos deste pacote, além de `etl/` (scripts locais de preparo da base). É possível fazer isso por Git (preferencial para manter pastas) ou pelo editor/upload de arquivos do GitHub respeitando os caminhos.
6. **Não apague os PDFs e diagramas antigos imediatamente**: eles podem servir como histórico da 1ª VA. O README passa a apontar a versão vigente em `docs/`.
7. Confirme que [`dashboard/index.html`](dashboard/index.html) abre no navegador, que os gráficos aparecem, e que as consultas possuem os CSVs correspondentes. Links Markdown devem abrir a partir da raiz.
8. No `README.md` e no entregável, inclua o **link correto e restrito** do Drive para o dump (ainda não fornecido aqui). Se o professor exigir arquivo no GitHub, combinar solução adequada porque o dump supera 100 MB e pode conter CPF/CNPJ.
9. Revisem a autoria: `markdown1.md` e o documento da 2ª VA têm listas de integrantes diferentes. Confirmar com os cinco.
10. Após commit e revisão, informar ao professor para ele liberar o repositório antes da publicação do vídeo (fora do escopo desta etapa).

## O que NÃO foi executado

- Nenhuma migração, DDL ou alteração do PostgreSQL.
- Nenhuma restauração do dump.
- Nenhum commit/push no GitHub remoto, nem reescrita do histórico.
- Nenhuma view do arquivo opcional `sql/04_views_OPCIONAIS_nao_implementadas.sql` foi criada.
- Nenhum vídeo ou slide foi criado.

## Conferências recomendadas (se houver tempo)

- Executar `sql/03_verificacao_banco.sql` **um SELECT de cada vez**, especialmente a consulta de precisão `NUMERIC` e de PKs/FKs. Com essas informações, ajustar o DDL de referência, se desejarem maior fidelidade.
- Restaurar o dump em um banco vazio de teste, executando `psql -X -v ON_ERROR_STOP=1 -f ...` conforme o guia; **não** restaurar sobre o banco original.
- Confirmar que o link do backup está com acesso adequado e não revela documentos pessoais a terceiros.
- A normalização até 3FN foi **avaliada, não implementada**; caso o professor exija implementação física, será outra etapa, mediante autorização e reprocessamento da origem.
