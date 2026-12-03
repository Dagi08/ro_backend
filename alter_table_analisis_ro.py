from app.database import engine, DB_ENGINE
from sqlalchemy import text, inspect

# Columnas del Análisis RO que el front enviaba pero no se guardaban.
TEXT_TYPE = "VARCHAR(MAX)" if DB_ENGINE == "mssql" else "TEXT"

COLUMNS = {
    "Jefe_Nombre": "VARCHAR(200)",
    "Jefe_Cargo": "VARCHAR(200)",
    "Factor_Riesgo": "VARCHAR(200)",
    "Estado_Evento": "VARCHAR(50)",
    "Descripcion_Recupero": TEXT_TYPE,
    "Codigo_Riesgo": "VARCHAR(50)",
    "Tipo_Afectacion_Riesgo": "VARCHAR(50)",
    "Nivel_Exposicion": "VARCHAR(20)",
}


def run_alter():
    print(f"Starting ALTER TABLE script for Analisis RO ({DB_ENGINE})...")
    existing = {c["name"].lower() for c in inspect(engine).get_columns("RO_EVDP_SOLICITUDES")}

    with engine.begin() as conn:
        for col, col_type in COLUMNS.items():
            if col.lower() in existing:
                print(f"Skip (ya existe): {col}")
                continue
            query = f"ALTER TABLE RO_EVDP_SOLICITUDES ADD {col} {col_type};"
            conn.execute(text(query))
            print(f"Success: {query}")


if __name__ == '__main__':
    run_alter()
