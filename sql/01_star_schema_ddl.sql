-- ============================================================================
-- MODELO DIMENSIONAL (STAR-SCHEMA) PARA ANALÍTICA COMERCIAL Y GOBERNANZA BI
-- ============================================================================

-- 1. Dimensión Geográfica / Regional
CREATE TABLE IF NOT EXISTS dim_region (
    region_sk INTEGER PRIMARY KEY,
    region_code VARCHAR(10) NOT NULL UNIQUE,
    region_name VARCHAR(60) NOT NULL,
    country_name VARCHAR(50) NOT NULL,
    business_unit VARCHAR(50) NOT NULL
);

-- 2. Dimensión Producto / Línea de Negocio
CREATE TABLE IF NOT EXISTS dim_product (
    product_sk INTEGER PRIMARY KEY,
    sku_code VARCHAR(20) NOT NULL UNIQUE,
    product_name VARCHAR(120) NOT NULL,
    category_name VARCHAR(60) NOT NULL,
    therapeutic_or_vertical VARCHAR(80) NOT NULL
);

-- 3. Tabla de Seguridad y Mapeo de Roles (Gobernanza RLS)
CREATE TABLE IF NOT EXISTS sec_user_region_access (
    user_email VARCHAR(120) NOT NULL,
    role_name VARCHAR(50) NOT NULL,
    region_code VARCHAR(10) NOT NULL,
    access_level VARCHAR(20) DEFAULT 'READ_ONLY',
    PRIMARY KEY (user_email, region_code)
);

-- 4. Tabla de Hechos Comerciales (Fact Table)
CREATE TABLE IF NOT EXISTS fact_commercial_performance (
    fact_id INTEGER PRIMARY KEY,
    period_key VARCHAR(7) NOT NULL, -- Formato YYYY-MM
    region_sk INTEGER NOT NULL,
    product_sk INTEGER NOT NULL,
    units_sold INTEGER NOT NULL CHECK (units_sold >= 0),
    gross_revenue_usd DECIMAL(14, 2) NOT NULL,
    net_margin_usd DECIMAL(14, 2) NOT NULL,
    FOREIGN KEY (region_sk) REFERENCES dim_region(region_sk),
    FOREIGN KEY (product_sk) REFERENCES dim_product(product_sk)
);

CREATE INDEX IF NOT EXISTS idx_fact_period ON fact_commercial_performance(period_key);
CREATE INDEX IF NOT EXISTS idx_fact_region ON fact_commercial_performance(region_sk);
