"""
Migración única de la base de datos (SQLite o SQL Server, según DB_ENGINE del .env).

Compara los modelos de app/models.py con la base real y:
  1. Crea las tablas que no existan.
  2. Agrega las columnas que falten (nunca borra ni modifica columnas existentes).

Se puede ejecutar cuantas veces se quiera: lo que ya existe se omite.

Uso (desde la carpeta del backend):
    python migrate.py            # aplica los cambios
    python migrate.py --dry-run  # solo muestra lo que haría
"""
import sys

from sqlalchemy import inspect, text, String, Text

from app.database import engine, Base, DB_ENGINE
from app import models  # noqa: F401  (registra los modelos en Base)


def column_type_sql(col) -> str:
    """Tipo SQL de la columna para el motor actual."""
    is_long_text = isinstance(col.type, Text) or (isinstance(col.type, String) and col.type.length is None)
    if is_long_text:
        return "VARCHAR(MAX)" if DB_ENGINE == "mssql" else "TEXT"
    return col.type.compile(dialect=engine.dialect)


def run(dry_run: bool = False) -> None:
    print(f"Migración ({DB_ENGINE}){' — DRY RUN' if dry_run else ''}")
    insp = inspect(engine)
    pending = []

    for table in Base.metadata.sorted_tables:
        if not insp.has_table(table.name):
            pending.append(("table", table, None))
            continue
        existing = {c["name"].lower() for c in insp.get_columns(table.name)}
        for col in table.columns:
            if col.name.lower() not in existing:
                pending.append(("column", table, col))

    if not pending:
        print("La base ya está al día. Nada que hacer.")
        return

    with engine.begin() as conn:
        for kind, table, col in pending:
            if kind == "table":
                print(f"  + tabla  {table.name}")
                if not dry_run:
                    table.create(bind=conn)
            else:
                ddl = f"ALTER TABLE {table.name} ADD {col.name} {column_type_sql(col)}"
                print(f"  + columna {table.name}.{col.name}  ({ddl})")
                if not dry_run:
                    conn.execute(text(ddl))

    print("Listo." if not dry_run else "Fin del dry run: no se aplicó ningún cambio.")


if __name__ == "__main__":
    run(dry_run="--dry-run" in sys.argv)
