"""
Migración única de la base de datos (SQLite o SQL Server, según DB_ENGINE del .env).

Compara los modelos de app/models.py con la base real y:
  1. Crea las tablas que no existan.
  2. Agrega las columnas que falten.
  3. Amplía las columnas de texto cuyo largo en el modelo sea mayor que en la base
     (ej. VARCHAR(10) → VARCHAR(30)). Solo en SQL Server: SQLite no controla el largo.
     Nunca borra columnas, nunca las achica ni les cambia el tipo.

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


def needs_widening(model_col, db_col) -> bool:
    """True si la columna de texto del modelo es más larga que la de la base (solo SQL Server)."""
    if DB_ENGINE != "mssql":
        return False
    if not isinstance(model_col.type, String) or isinstance(model_col.type, Text):
        return False
    model_len = model_col.type.length
    db_len = getattr(db_col["type"], "length", None)
    if model_len is None or db_len is None or db_len == -1:  # -1 / None = MAX
        return False
    return model_len > db_len


def run(dry_run: bool = False) -> None:
    print(f"Migración ({DB_ENGINE}){' — DRY RUN' if dry_run else ''}")
    insp = inspect(engine)
    pending = []

    for table in Base.metadata.sorted_tables:
        if not insp.has_table(table.name):
            pending.append(("table", table, None))
            continue
        existing = {c["name"].lower(): c for c in insp.get_columns(table.name)}
        for col in table.columns:
            db_col = existing.get(col.name.lower())
            if db_col is None:
                pending.append(("column", table, col))
            elif needs_widening(col, db_col):
                pending.append(("widen", table, (col, db_col)))

    if not pending:
        print("La base ya está al día. Nada que hacer.")
        return

    with engine.begin() as conn:
        for kind, table, col in pending:
            if kind == "table":
                print(f"  + tabla  {table.name}")
                if not dry_run:
                    table.create(bind=conn)
            elif kind == "column":
                ddl = f"ALTER TABLE {table.name} ADD {col.name} {column_type_sql(col)}"
                print(f"  + columna {table.name}.{col.name}  ({ddl})")
                if not dry_run:
                    conn.execute(text(ddl))
            else:
                model_col, db_col = col
                nullability = "NULL" if db_col.get("nullable", True) else "NOT NULL"
                ddl = (f"ALTER TABLE {table.name} ALTER COLUMN {db_col['name']} "
                       f"{column_type_sql(model_col)} {nullability}")
                print(f"  ~ amplía  {table.name}.{db_col['name']}  "
                      f"({db_col['type'].length} → {model_col.type.length})  ({ddl})")
                if not dry_run:
                    conn.execute(text(ddl))

    print("Listo." if not dry_run else "Fin del dry run: no se aplicó ningún cambio.")


if __name__ == "__main__":
    run(dry_run="--dry-run" in sys.argv)
