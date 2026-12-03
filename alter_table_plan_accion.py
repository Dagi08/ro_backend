from app.database import engine, DB_ENGINE
from sqlalchemy import text, inspect

# Plan_Accion ya existe (guarda el Código del plan). Se agregan las columnas restantes.
TEXT_TYPE = "VARCHAR(MAX)" if DB_ENGINE == "mssql" else "TEXT"

COLUMNS = {
    "Plan_Descripcion": TEXT_TYPE,
    "Plan_Responsable": "VARCHAR(200)",
    "Plan_Area": "VARCHAR(150)",
    "Plan_Unidad": "VARCHAR(150)",
    "Plan_Fecha_Implementacion": "VARCHAR(20)",
    "Plan_Estado": "VARCHAR(50)",
}


def run_alter():
    print(f"Starting ALTER TABLE script for Plan de Acción ({DB_ENGINE})...")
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
