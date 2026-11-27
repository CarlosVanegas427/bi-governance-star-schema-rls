import os
import logging
import pandas as pd
from sqlalchemy import create_engine, text

logger = logging.getLogger(__name__)


class RLSGovernanceAuditor:
    """
    Construye el esquema estrella, carga datos sintéticos de prueba y audita
    que el aislamiento de filas (Row-Level Security) funcione por perfil de usuario.
    """

    def __init__(self, db_url: str = "sqlite:///output/governance_warehouse.db"):
        if db_url.startswith("sqlite:///"):
            os.makedirs(os.path.dirname(db_url.replace("sqlite:///", "")), exist_ok=True)
        self.engine = create_engine(db_url)

    def inicializar_esquema(self, ddl_path: str = "sql/01_star_schema_ddl.sql"):
        with open(ddl_path, mode="r", encoding="utf-8") as f:
            sql_script = f.read()

        with self.engine.begin() as conn:
            for statement in sql_script.split(";"):
                stmt = statement.strip()
                if stmt:
                    conn.execute(text(stmt))
        logger.info("Esquema Star-Schema inicializado correctamente.")

    def cargar_datos_gobernanza(self):
        regiones = pd.DataFrame([
            {"region_sk": 1, "region_code": "REG-NORTE", "region_name": "Región Norte", "country_name": "Colombia", "business_unit": "Andina"},
            {"region_sk": 2, "region_code": "REG-CENTRO", "region_name": "Región Centro", "country_name": "Colombia", "business_unit": "Andina"},
            {"region_sk": 3, "region_code": "REG-SUR", "region_name": "Región Sur", "country_name": "Colombia", "business_unit": "Andina"},
        ])

        productos = pd.DataFrame([
            {"product_sk": 10, "sku_code": "SKU-01", "product_name": "Solución Analítica Core", "category_name": "Software", "therapeutic_or_vertical": "Enterprise"},
            {"product_sk": 20, "sku_code": "SKU-02", "product_name": "Conector Cloud Data", "category_name": "Infraestructura", "therapeutic_or_vertical": "Cloud"},
        ])

        permisos = pd.DataFrame([
            # VP Nacional tiene acceso a las 3 regiones
            {"user_email": "vp.nacional@empresa.com", "role_name": "VP_NACIONAL", "region_code": "REG-NORTE", "access_level": "FULL"},
            {"user_email": "vp.nacional@empresa.com", "role_name": "VP_NACIONAL", "region_code": "REG-CENTRO", "access_level": "FULL"},
            {"user_email": "vp.nacional@empresa.com", "role_name": "VP_NACIONAL", "region_code": "REG-SUR", "access_level": "FULL"},
            # Director Norte solo ve REG-NORTE
            {"user_email": "dir.norte@empresa.com", "role_name": "DIRECTOR_REGIONAL", "region_code": "REG-NORTE", "access_level": "READ_ONLY"},
            # Analista Centro solo ve REG-CENTRO
            {"user_email": "analista.centro@empresa.com", "role_name": "ANALISTA_BI", "region_code": "REG-CENTRO", "access_level": "READ_ONLY"},
        ])

        hechos = pd.DataFrame([
            {"fact_id": 1, "period_key": "2025-01", "region_sk": 1, "product_sk": 10, "units_sold": 120, "gross_revenue_usd": 45000.0, "net_margin_usd": 21000.0},
            {"fact_id": 2, "period_key": "2025-01", "region_sk": 2, "product_sk": 10, "units_sold": 200, "gross_revenue_usd": 78000.0, "net_margin_usd": 36000.0},
            {"fact_id": 3, "period_key": "2025-01", "region_sk": 3, "product_sk": 20, "units_sold": 95, "gross_revenue_usd": 31000.0, "net_margin_usd": 14500.0},
            {"fact_id": 4, "period_key": "2025-02", "region_sk": 1, "product_sk": 20, "units_sold": 150, "gross_revenue_usd": 52000.0, "net_margin_usd": 24000.0},
        ])

        regiones.to_sql("dim_region", con=self.engine, if_exists="replace", index=False)
        productos.to_sql("dim_product", con=self.engine, if_exists="replace", index=False)
        permisos.to_sql("sec_user_region_access", con=self.engine, if_exists="replace", index=False)
        hechos.to_sql("fact_commercial_performance", con=self.engine, if_exists="replace", index=False)
        logger.info("Datos dimensionales y matriz de permisos RLS cargados.")

    def auditar_acceso_por_usuario(self) -> pd.DataFrame:
        query_rls = """
        SELECT
            s.user_email,
            s.role_name,
            COUNT(f.fact_id) AS registros_visibles,
            GROUP_CONCAT(DISTINCT r.region_code) AS regiones_autorizadas,
            COALESCE(SUM(f.gross_revenue_usd), 0) AS ingresos_visibles_usd
        FROM sec_user_region_access s
        INNER JOIN dim_region r ON s.region_code = r.region_code
        LEFT JOIN fact_commercial_performance f ON r.region_sk = f.region_sk
        GROUP BY s.user_email, s.role_name
        ORDER BY ingresos_visibles_usd DESC
        """
        df_auditoria = pd.read_sql(query_rls, con=self.engine)
        reporte_path = "output/auditoria_rls_resultados.csv"
        df_auditoria.to_csv(reporte_path, index=False, encoding="utf-8-sig")
        logger.info(f"Auditoría RLS completada. Reporte guardado en: {reporte_path}")
        return df_auditoria
