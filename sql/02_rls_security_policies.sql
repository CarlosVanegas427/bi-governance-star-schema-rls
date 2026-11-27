-- ============================================================================
-- IMPLEMENTACIÓN DE ROW-LEVEL SECURITY (RLS) EN POSTGRESQL & POWER BI
-- ============================================================================

-- 1. Vista gobernada que cruza los hechos con la matriz de permisos
CREATE OR REPLACE VIEW vw_governed_commercial_performance AS
SELECT
    f.fact_id,
    f.period_key,
    r.region_code,
    r.region_name,
    r.country_name,
    p.sku_code,
    p.product_name,
    p.category_name,
    f.units_sold,
    f.gross_revenue_usd,
    f.net_margin_usd,
    s.user_email AS authorized_user,
    s.role_name
FROM fact_commercial_performance f
INNER JOIN dim_region r ON f.region_sk = r.region_sk
INNER JOIN dim_product p ON f.product_sk = p.product_sk
INNER JOIN sec_user_region_access s ON r.region_code = s.region_code;

-- 2. Política nativa Row-Level Security para PostgreSQL (Producción)
-- Nota: Requiere definir SET app.current_user_email = 'usuario@empresa.com' en la sesión.
/*
ALTER TABLE fact_commercial_performance ENABLE ROW LEVEL SECURITY;

CREATE POLICY rls_region_isolation_policy
ON fact_commercial_performance
FOR SELECT
USING (
    region_sk IN (
        SELECT r.region_sk
        FROM dim_region r
        JOIN sec_user_region_access s ON r.region_code = s.region_code
        WHERE s.user_email = current_setting('app.current_user_email', true)
    )
);
*/

-- 3. Equivalencia de Regla DAX en Power BI (Manage Roles -> Tabla sec_user_region_access):
-- [user_email] = USERPRINCIPALNAME()
