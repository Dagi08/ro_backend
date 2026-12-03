"""
Carga los CSV exportados (carpeta ../DATABASE) en la base SQLite local.

Uso (desde la carpeta backend):
    .venv\\Scripts\\python seed_sqlite.py          # carga solo si las tablas están vacías
    .venv\\Scripts\\python seed_sqlite.py --reset  # borra y recarga todo
"""
import csv
import os
import sys
from datetime import datetime

csv.field_size_limit(2**31 - 1)  # Contenido_Base64 es muy grande

from app.database import engine, SessionLocal, init_db, Base, DB_ENGINE
from app.models import UsuarioDB, EvdpSolicitudDB, EvdpAdjuntoDB
from sqlalchemy import Boolean, DateTime, Integer

CSV_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "DATABASE")

TABLES = [
    (UsuarioDB, "RO_USUARIOS.csv"),
    (EvdpSolicitudDB, "RO_EVDP_SOLICITUDES.csv"),
    (EvdpAdjuntoDB, "RO_EVDP_ADJUNTOS.csv"),
]


def convert(value, col_type):
    if value is None or value == "":
        return None
    if isinstance(col_type, Boolean):
        return value.strip().lower() in ("true", "1", "yes", "si")
    if isinstance(col_type, Integer):
        return int(value)
    if isinstance(col_type, DateTime):
        for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                pass
        return None
    return value


def load_table(db, model, filename):
    path = os.path.join(CSV_DIR, filename)
    if not os.path.exists(path):
        print(f"  [skip] {filename} no existe")
        return
    # Mapa: nombre de columna en BD -> (atributo python, tipo)
    cols = {c.name: (attr.key, c.type) for attr in model.__mapper__.column_attrs for c in attr.columns}

    count = 0
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter=";"):
            data = {}
            for col_name, raw in row.items():
                if col_name in cols:
                    attr, typ = cols[col_name]
                    data[attr] = convert(raw, typ)
            db.add(model(**data))
            count += 1
    print(f"  {model.__tablename__}: {count} filas")


def main():
    if DB_ENGINE == "mssql":
        sys.exit("DB_ENGINE=mssql: este script es solo para SQLite.")

    reset = "--reset" in sys.argv
    if reset:
        Base.metadata.drop_all(bind=engine)
    init_db()

    db = SessionLocal()
    try:
        if not reset and db.query(UsuarioDB).first():
            print("La base ya tiene datos. Usa --reset para recargar.")
            return
        print(f"Cargando CSV desde {os.path.abspath(CSV_DIR)} ...")
        for model, filename in TABLES:
            load_table(db, model, filename)
        db.commit()
        print("Listo.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
