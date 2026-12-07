-- CONSULTAS DE VERIFICAÇÃO — SOMENTE LEITURA.
-- Cada consulta pode ser executada separadamente no Query Tool do pgAdmin.
-- O banco da equipe ainda não foi acessado por este pacote.

-- 1. Contagens das tabelas:
SELECT 'municipio' AS tabela, COUNT(*) AS registros FROM public.municipio
UNION ALL SELECT 'unidade_gestora', COUNT(*) FROM public.unidade_gestora
UNION ALL SELECT 'fornecedor', COUNT(*) FROM public.fornecedor
UNION ALL SELECT 'licitacao', COUNT(*) FROM public.licitacao
UNION ALL SELECT 'contrato', COUNT(*) FROM public.contrato
UNION ALL SELECT 'despesa', COUNT(*) FROM public.despesa;

-- 2. Vínculos opcionais em despesas:
SELECT COUNT(*) AS despesas,
       COUNT(*) FILTER (WHERE id_fornecedor IS NULL) AS sem_fornecedor,
       COUNT(*) FILTER (WHERE id_contrato IS NULL) AS sem_contrato,
       COUNT(*) FILTER (WHERE id_unidade_gestora IS NULL) AS sem_ug
FROM public.despesa;

-- 3. Vínculos opcionais em contratos:
SELECT COUNT(*) AS contratos,
       COUNT(*) FILTER (WHERE id_licitacao IS NULL) AS sem_licitacao,
       COUNT(*) FILTER (WHERE id_fornecedor IS NULL) AS sem_fornecedor,
       COUNT(*) FILTER (WHERE id_unidade_gestora IS NULL) AS sem_ug
FROM public.contrato;

-- 4. Precisão REAL de colunas monetárias (não veio no CSV de metadados):
SELECT table_name,column_name,numeric_precision,numeric_scale
FROM information_schema.columns
WHERE table_schema='public' AND data_type='numeric'
ORDER BY table_name,ordinal_position;

-- 5. PKs e FKs implantadas:
SELECT tc.table_name,tc.constraint_type,tc.constraint_name,kcu.column_name
FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu
  ON kcu.table_schema=tc.table_schema
 AND kcu.table_name=tc.table_name
 AND kcu.constraint_name=tc.constraint_name
WHERE tc.table_schema='public'
  AND tc.constraint_type IN ('PRIMARY KEY','FOREIGN KEY')
ORDER BY tc.table_name,tc.constraint_type,kcu.ordinal_position;

-- 6. Distribuição das despesas por ano:
SELECT ano_referencia,COUNT(*) AS despesas,
       SUM(valor_empenhado) AS empenhado,
       SUM(valor_pago) AS pago
FROM public.despesa GROUP BY ano_referencia ORDER BY ano_referencia;
