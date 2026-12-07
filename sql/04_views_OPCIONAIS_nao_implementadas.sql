-- OPCIONAL — NÃO FOI EXECUTADO NO BANCO DA EQUIPE.
-- Se a equipe optar por criar views, executar cada CREATE VIEW no pgAdmin.
-- Views comuns NÃO pré-calculam resultados e NÃO garantem maior desempenho.
-- Nenhuma alteração é feita pelo simples ato de adicionar este arquivo ao GitHub.

CREATE OR REPLACE VIEW public.vw_despesas_municipais_2018_2024 AS
SELECT d.id_despesa, d.ano_referencia, d.valor_pago, d.valor_empenhado,
       d.funcao, d.subfuncao, d.id_fornecedor,
       m.id_municipio, m.nome AS municipio, m.codigo_ibge
FROM public.despesa d
JOIN public.unidade_gestora ug ON ug.id_unidade_gestora=d.id_unidade_gestora
JOIN public.municipio m ON m.id_municipio=ug.id_municipio
WHERE d.ano_referencia BETWEEN 2018 AND 2024;

CREATE OR REPLACE VIEW public.vw_contratos_procedimentos_2018_2024 AS
SELECT c.id_contrato,c.id_fornecedor,c.valor_contrato,
       l.id_licitacao,l.ano AS ano_licitacao,l.modalidade,
       m.nome AS municipio,m.codigo_ibge
FROM public.contrato c
JOIN public.licitacao l ON l.id_licitacao=c.id_licitacao
JOIN public.unidade_gestora ug ON ug.id_unidade_gestora=c.id_unidade_gestora
JOIN public.municipio m ON m.id_municipio=ug.id_municipio
WHERE l.ano BETWEEN 2018 AND 2024;
