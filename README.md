# 🛡️ BI Governance & Star-Schema Modeling with Row-Level Security (RLS)

Implementación de referencia de **Modelado Dimensional (Star-Schema)** y **Gobernanza de Datos con Seguridad a Nivel de Fila (RLS)** diseñada para entornos analíticos corporativos (**PostgreSQL / Redshift** y **Power BI**), acompañada de un motor automatizado de auditoría de permisos en **Python**.

---

## 🏗️ Modelo Dimensional & Matriz de Seguridad (ERD)

~~~mermaid
erDiagram
    FACT_COMMERCIAL_PERFORMANCE {
        int fact_id PK
        string period_key
        int region_sk FK
        int product_sk FK
        int units_sold
        decimal gross_revenue_usd
        decimal net_margin_usd
    }
    DIM_REGION {
        int region_sk PK
        string region_code
        string region_name
        string country_name
        string business_unit
    }
    DIM_PRODUCT {
        int product_sk PK
        string sku_code
        string product_name
        string category_name
    }
    SEC_USER_REGION_ACCESS {
        string user_email PK
        string role_name
        string region_code FK
        string access_level
    }

    DIM_REGION ||--o{ FACT_COMMERCIAL_PERFORMANCE : "filtra"
    DIM_PRODUCT ||--o{ FACT_COMMERCIAL_PERFORMANCE : "clasifica"
    DIM_REGION ||--o{ SEC_USER_REGION_ACCESS : "gobierna_acceso"
~~~

## 🚀 Componentes del Proyecto

* **Modelado Estrella (`sql/01_star_schema_ddl.sql`):** Definición de tabla de hechos comercial, dimensiones con llaves subrogadas e índices optimizados para consultas analíticas.
* **Políticas RLS (`sql/02_rls_security_policies.sql`):** Vistas gobernadas, políticas nativas `ENABLE ROW LEVEL SECURITY` para PostgreSQL y su regla equivalente en **DAX** (`USERPRINCIPALNAME()`) para modelos semánticos en Power BI.
* **Auditoría Automatizada (`src/rls_auditor.py`):** Script en Python + SQLAlchemy que valida el aislamiento de datos entre distintos roles (`VP_NACIONAL`, `DIRECTOR_REGIONAL`, `ANALISTA_BI`) y exporta evidencia auditada en CSV.

---

## 🛠️ Instalación y Ejecución

~~~bash
# 1. Clonar el repositorio
git clone https://github.com/CarlosVanegas427/bi-governance-star-schema-rls.git
cd bi-governance-star-schema-rls

# 2. Instalar dependencias
# En Windows (usando el lanzador py):
py -m pip install -r requirements.txt

# En Linux / Mac (o Windows con Python en PATH):
# pip install -r requirements.txt

# 3. Ejecutar la simulación y auditoría RLS
py main.py
~~~

---

## 👨‍💻 Autor

**Carlos Fernando Vanegas Alfonso**  
*Ingeniero de Datos & Especialista en Automatización e Inteligencia Artificial*  
[LinkedIn](https://www.linkedin.com/in/carlos-vanegas-0a2897218/) | [GitHub](https://github.com/CarlosVanegas427)
