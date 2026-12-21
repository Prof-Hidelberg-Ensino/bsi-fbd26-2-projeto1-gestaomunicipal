# Segurança antes de tornar o GitHub público

## Achado do ZIP original

O código publicado continha **senhas em texto simples** nos dois scripts Python `ExtrairDados.py` e `MigraDados.py` (hoje em `scripts/`). As versões incluídas neste pacote eliminam os valores fixos e leem credenciais de variáveis de ambiente. **Esses scripts são protótipos históricos e não foram validados como ETL reproduzível do banco atual.**

## Ações obrigatórias que dependem da equipe

1. **Trocar/revogar as senhas antigas** nos serviços onde foram usadas, inclusive se foram reutilizadas. Alterar o arquivo no GitHub não revoga a credencial.
2. **Revisar todo o histórico de commits**: remover a senha apenas do último conteúdo **não apaga a senha de commits anteriores**. Para um repositório privado que será tornado público, coordenar uma reescrita segura do histórico (por exemplo, `git filter-repo` ou procedimento oficial da hospedagem), considerando o impacto de `force push` nos clones dos demais integrantes. Se não tiverem experiência, pedir assistência ao professor/ao integrante que administra o Git antes de torná-lo público.
3. Procurar outros segredos em PDFs, notebooks, `.env`, dumps e scripts, **não só nesses dois arquivos**. Não colocar backup bruto com CPF/CNPJ em repositório público.
4. Confirmar o acesso restrito ao backup no Drive. Não incluir senhas em scripts ou instruções.
5. Se forem usados links públicos para chats de IA, **revisar o conteúdo do chat antes de divulgar** para não publicar senhas, CPFs ou documentos pessoais exibidos durante o desenvolvimento.

**Estado:** este pacote corrige **os arquivos atuais**; NÃO reescreve o Git remoto, NÃO revoga credenciais e NÃO altera a configuração de visibilidade do repositório.
