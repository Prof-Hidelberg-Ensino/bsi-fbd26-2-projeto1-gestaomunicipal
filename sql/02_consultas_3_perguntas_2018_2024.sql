-- PROJETO FBD / TCE-PE — COMPARAÇÃO EXPLORATÓRIA DE 5 MUNICÍPIOS, 2018–2024
-- Esquema confirmado no pgAdmin: municipio, unidade_gestora, fornecedor, licitacao, contrato, despesa.
-- SOMENTE SELECT: não modifica dados, tabelas, usuários, nem o backup.
-- Municípios inicialmente selecionados: Caruaru (2604106), Petrolina (2611101),
-- Recife (2611606), Salgueiro (2612208), Serra Talhada (2613909).
-- Execute UM BLOCO POR VEZ (selecione do WITH ou SELECT até o ; e pressione F5).
-- Use o ícone de download do Data Output para exportar o CSV com cabeçalho (UTF-8).
-- Período: ano da despesa 2018–2024; na pergunta 2: ano da licitação 2018–2024.
-- ATENÇÃO: cerca de 47,6% das despesas não têm id_fornecedor; nenhum id_contrato de despesa está preenchido.
-- Não confunda 'modalidade' de licitação com modalidade de aplicação orçamentária.
-- Os números resultantes SÓ estarão validados após executar no PostgreSQL da equipe.

-- ============================================================================
-- BLOCO 0 — VALIDAÇÃO DAS CINCO CIDADES. Salvar como 00_cobertura_cidades.csv
-- Confirma nomes, códigos IBGE, número de UGs e número de despesas no período.
-- ============================================================================
SELECT m.nome AS municipio,
       m.codigo_ibge,
       COUNT(DISTINCT ug.id_unidade_gestora) AS unidades_gestoras,
       COUNT(d.id_despesa) AS despesas_2018_2024,
       COUNT(d.id_despesa) FILTER (WHERE d.id_fornecedor IS NULL) AS despesas_sem_fornecedor,
       COALESCE(SUM(d.valor_pago),0) AS valor_pago_total
FROM public.municipio m
LEFT JOIN public.unidade_gestora ug ON ug.id_municipio = m.id_municipio
LEFT JOIN public.despesa d ON d.id_unidade_gestora = ug.id_unidade_gestora
                            AND d.ano_referencia BETWEEN 2018 AND 2024
WHERE m.codigo_ibge IN (2604106,2611101,2611606,2612208,2613909)
GROUP BY m.id_municipio, m.nome, m.codigo_ibge
ORDER BY m.nome;

-- ============================================================================
-- BLOCO 1 — PERGUNTA 1 (RESUMO). Salvar como 01_concentracao_municipios.csv
-- Em cada município, o top 5 de valores PAGOS e o top 5 de valores EMPENHADOS
-- são calculados SEPARADAMENTE. Denominadores: apenas fornecedor identificado.
-- Também fornece porcentagem sobre o valor TOTAL e cobertura para transparência.
-- ============================================================================
WITH base AS (
  SELECT ug.id_municipio, d.id_fornecedor,
         COALESCE(d.valor_pago,0) AS pago,
         COALESCE(d.valor_empenhado,0) AS empenhado
  FROM public.despesa d
  JOIN public.unidade_gestora ug ON ug.id_unidade_gestora = d.id_unidade_gestora
  JOIN public.municipio m ON m.id_municipio = ug.id_municipio
  WHERE d.ano_referencia BETWEEN 2018 AND 2024
    AND m.codigo_ibge IN (2604106,2611101,2611606,2612208,2613909)
), totais AS (
  SELECT id_municipio,
         COUNT(*) AS quantidade_despesas,
         COUNT(*) FILTER (WHERE id_fornecedor IS NULL) AS despesas_sem_fornecedor,
         SUM(pago) AS total_pago,
         SUM(empenhado) AS total_empenhado,
         COALESCE(SUM(pago) FILTER (WHERE id_fornecedor IS NOT NULL),0) AS pago_identificado,
         COALESCE(SUM(empenhado) FILTER (WHERE id_fornecedor IS NOT NULL),0) AS empenhado_identificado
  FROM base GROUP BY id_municipio
), por_fornecedor AS (
  SELECT id_municipio,id_fornecedor,
         SUM(pago) AS pago, SUM(empenhado) AS empenhado
  FROM base WHERE id_fornecedor IS NOT NULL
  GROUP BY id_municipio,id_fornecedor
), rankings AS (
  SELECT *,
    ROW_NUMBER() OVER (PARTITION BY id_municipio ORDER BY pago DESC,id_fornecedor) AS pos_pago,
    ROW_NUMBER() OVER (PARTITION BY id_municipio ORDER BY empenhado DESC,id_fornecedor) AS pos_empenhado
  FROM por_fornecedor
), cinco AS (
  SELECT id_municipio,
         COALESCE(SUM(pago) FILTER (WHERE pos_pago <= 5),0) AS top5_pago,
         COALESCE(SUM(empenhado) FILTER (WHERE pos_empenhado <= 5),0) AS top5_empenhado
  FROM rankings GROUP BY id_municipio
)
SELECT m.nome AS municipio,
       t.quantidade_despesas,t.despesas_sem_fornecedor,
       ROUND(100.0*t.despesas_sem_fornecedor/NULLIF(t.quantidade_despesas,0),2) AS pct_despesas_sem_fornecedor,
       t.total_pago,t.pago_identificado,COALESCE(c.top5_pago,0) AS top5_pago,
       ROUND(100.0*COALESCE(c.top5_pago,0)/NULLIF(t.pago_identificado,0),2) AS pct_top5_pago_identificado,
       ROUND(100.0*COALESCE(c.top5_pago,0)/NULLIF(t.total_pago,0),2) AS pct_top5_pago_total,
       t.total_empenhado,t.empenhado_identificado,COALESCE(c.top5_empenhado,0) AS top5_empenhado,
       ROUND(100.0*COALESCE(c.top5_empenhado,0)/NULLIF(t.empenhado_identificado,0),2) AS pct_top5_empenhado_identificado,
       ROUND(100.0*COALESCE(c.top5_empenhado,0)/NULLIF(t.total_empenhado,0),2) AS pct_top5_empenhado_total
FROM totais t
JOIN public.municipio m ON m.id_municipio=t.id_municipio
LEFT JOIN cinco c ON c.id_municipio=t.id_municipio
ORDER BY m.nome;

-- ============================================================================
-- BLOCO 1B — PERGUNTA 1 (DETALHES). Salvar como 01b_top5_fornecedores.csv
-- Identifica nomes dos 5 maiores POR VALOR PAGO de cada cidade e o valor empenhado
-- dos mesmos fornecedores. Ranking por empenhado pode ser diferente do ranking pago.
-- Não exporta CNPJ/CPF nem IDs pessoais.
-- ============================================================================
WITH por_fornecedor AS (
  SELECT m.nome AS municipio,d.id_fornecedor,
         SUM(COALESCE(d.valor_pago,0)) AS valor_pago,
         SUM(COALESCE(d.valor_empenhado,0)) AS valor_empenhado
  FROM public.despesa d
  JOIN public.unidade_gestora ug ON ug.id_unidade_gestora=d.id_unidade_gestora
  JOIN public.municipio m ON m.id_municipio=ug.id_municipio
  WHERE d.ano_referencia BETWEEN 2018 AND 2024
    AND m.codigo_ibge IN (2604106,2611101,2611606,2612208,2613909)
    AND d.id_fornecedor IS NOT NULL
  GROUP BY m.nome,d.id_fornecedor
), ranked AS (
  SELECT *,ROW_NUMBER() OVER (PARTITION BY municipio ORDER BY valor_pago DESC,id_fornecedor) AS posicao
  FROM por_fornecedor
)
SELECT r.municipio,r.posicao,f.nome_razao_social AS fornecedor,
       r.valor_pago,r.valor_empenhado
FROM ranked r
JOIN public.fornecedor f ON f.id_fornecedor=r.id_fornecedor
WHERE r.posicao<=5
ORDER BY r.municipio,r.posicao;

-- ============================================================================
-- BLOCO 2 — PERGUNTA 2. Salvar como 02_modalidades_recorrencia.csv
-- Recorrente = fornecedor contratado por pelo menos DUAS licitações DISTINTAS
-- da MESMA modalidade no MESMO município, de 2018 a 2024.
-- Fonte da modalidade: EXCLUSIVAMENTE licitacao.modalidade.
-- O município é associado à unidade gestora do CONTRATO; NÃO a despesa.
-- Não afirmar que modalidade determina os pagamentos: id_contrato da despesa é NULL.
-- ============================================================================
WITH vinculos AS (
  SELECT m.nome AS municipio,
         COALESCE(NULLIF(BTRIM(l.modalidade),''),'Não informada') AS modalidade_licitacao,
         c.id_fornecedor,c.id_contrato,l.id_licitacao
  FROM public.contrato c
  JOIN public.licitacao l ON l.id_licitacao=c.id_licitacao
  JOIN public.unidade_gestora ug ON ug.id_unidade_gestora=c.id_unidade_gestora
  JOIN public.municipio m ON m.id_municipio=ug.id_municipio
  WHERE l.ano BETWEEN 2018 AND 2024
    AND m.codigo_ibge IN (2604106,2611101,2611606,2612208,2613909)
), por_fornecedor AS (
  SELECT municipio,modalidade_licitacao,id_fornecedor,
         COUNT(DISTINCT id_licitacao) AS licitacoes_distintas,
         COUNT(DISTINCT id_contrato) AS contratos_distintos
  FROM vinculos
  GROUP BY municipio,modalidade_licitacao,id_fornecedor
)
SELECT municipio,modalidade_licitacao,
       COUNT(*) AS fornecedores_com_contrato,
       COUNT(*) FILTER (WHERE licitacoes_distintas>=2) AS fornecedores_recorrentes,
       ROUND(100.0*COUNT(*) FILTER (WHERE licitacoes_distintas>=2)/NULLIF(COUNT(*),0),2) AS pct_fornecedores_recorrentes,
       SUM(contratos_distintos) AS contratos_vinculados
FROM por_fornecedor
GROUP BY municipio,modalidade_licitacao
ORDER BY municipio,fornecedores_com_contrato DESC,modalidade_licitacao;

-- ============================================================================
-- BLOCO 3 — PERGUNTA 3. Salvar como 03_funcoes_diversidade.csv
-- Compara diversidade de fornecedores por FUNÇÃO orçamentária em cada município.
-- A coluna funcao pode conter código/descrição conforme o XML; verifique antes de
-- rotular 'Saúde', 'Educação' ou 'Obras'. Obras NÃO é, por si só, função orçamentária.
-- Os percentuais usam valores pagos apenas com fornecedor conhecido.
-- ============================================================================
WITH base AS (
  SELECT m.nome AS municipio,
         COALESCE(NULLIF(BTRIM(d.funcao),''),'Não informada') AS funcao,
         d.id_fornecedor,COALESCE(d.valor_pago,0) AS pago
  FROM public.despesa d
  JOIN public.unidade_gestora ug ON ug.id_unidade_gestora=d.id_unidade_gestora
  JOIN public.municipio m ON m.id_municipio=ug.id_municipio
  WHERE d.ano_referencia BETWEEN 2018 AND 2024
    AND m.codigo_ibge IN (2604106,2611101,2611606,2612208,2613909)
), cobertura AS (
  SELECT municipio,funcao,COUNT(*) AS despesas,
         COUNT(*) FILTER (WHERE id_fornecedor IS NULL) AS despesas_sem_fornecedor,
         SUM(pago) AS total_pago,
         COALESCE(SUM(pago) FILTER (WHERE id_fornecedor IS NOT NULL),0) AS pago_identificado
  FROM base GROUP BY municipio,funcao
), por_fornecedor AS (
  SELECT municipio,funcao,id_fornecedor,SUM(pago) AS pago
  FROM base WHERE id_fornecedor IS NOT NULL
  GROUP BY municipio,funcao,id_fornecedor
), ranking AS (
  SELECT *,ROW_NUMBER() OVER (
      PARTITION BY municipio,funcao ORDER BY pago DESC,id_fornecedor
  ) AS posicao
  FROM por_fornecedor
), diversidade AS (
  SELECT municipio,funcao,COUNT(*) AS fornecedores_distintos,
         COALESCE(SUM(pago) FILTER (WHERE posicao<=5),0) AS top5_pago
  FROM ranking GROUP BY municipio,funcao
)
SELECT c.municipio,c.funcao,c.despesas,c.despesas_sem_fornecedor,
       COALESCE(v.fornecedores_distintos,0) AS fornecedores_distintos,
       c.total_pago,c.pago_identificado,COALESCE(v.top5_pago,0) AS top5_pago,
       ROUND(100.0*COALESCE(v.top5_pago,0)/NULLIF(c.pago_identificado,0),2) AS pct_top5_pago_identificado
FROM cobertura c
LEFT JOIN diversidade v ON v.municipio=c.municipio AND v.funcao=c.funcao
ORDER BY c.municipio,c.total_pago DESC,c.funcao;

-- ============================================================================
-- BLOCO 4 — CHECAGEM DA MODALIDADE (OPCIONAL).
-- Lista as modalidades reais, sem pressupor que o texto esteja padronizado.
-- ============================================================================
SELECT COALESCE(NULLIF(BTRIM(l.modalidade),''),'Não informada') AS modalidade_licitacao,
       COUNT(*) AS licitacoes
FROM public.licitacao l
WHERE l.ano BETWEEN 2018 AND 2024
GROUP BY 1 ORDER BY licitacoes DESC;
