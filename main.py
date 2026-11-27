import logging
from src.rls_auditor import RLSGovernanceAuditor

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s"
)


def ejecutar_auditoria_gobernanza():
    auditor = RLSGovernanceAuditor(db_url="sqlite:///output/governance_warehouse.db")
    auditor.inicializar_esquema(ddl_path="sql/01_star_schema_ddl.sql")
    auditor.cargar_datos_gobernanza()

    df_resultado = auditor.auditar_acceso_por_usuario()
    print("\n=== RESULTADO DE AUDITORÍA ROW-LEVEL SECURITY (RLS) ===")
    print(df_resultado.to_string(index=False))


if __name__ == "__main__":
    ejecutar_auditoria_gobernanza()
