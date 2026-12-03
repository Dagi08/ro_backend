import os
import urllib
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# Cargar variables de entorno (si existe archivo .env)
load_dotenv()

# ==========================================
# CONFIGURACIÓN DE BASE DE DATOS
# ==========================================
# DB_ENGINE = "sqlite" (por defecto) | "mssql"
DB_ENGINE = os.getenv("DB_ENGINE", "sqlite").lower()

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if DB_ENGINE == "mssql":
    # ---------- SQL Server (corporativo) ----------
    # Instancia y base se leen del .env (no se versionan)
    SERVER = os.getenv("DB_SERVER")
    DATABASE = os.getenv("DB_NAME")
    DRIVER = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
    if not SERVER or not DATABASE:
        raise RuntimeError("Faltan DB_SERVER y/o DB_NAME en el archivo .env (requeridos con DB_ENGINE=mssql)")

    connection_string = (
        f"Driver={{{DRIVER}}};"
        f"Server={SERVER};"
        f"Database={DATABASE};"
        f"Trusted_Connection=yes;"
    )
    params = urllib.parse.quote_plus(connection_string)
    SQLALCHEMY_DATABASE_URL = f"mssql+pyodbc:///?odbc_connect={params}"
    connect_args = {}
else:
    # ---------- SQLite (local) ----------
    SQLITE_PATH = os.getenv("SQLITE_PATH", os.path.join(BACKEND_DIR, "ro_database.db"))
    SQLALCHEMY_DATABASE_URL = f"sqlite:///{SQLITE_PATH}"
    # FastAPI usa varios hilos: SQLite necesita check_same_thread=False
    connect_args = {"check_same_thread": False}

# pool_pre_ping=True ayuda a detectar conexiones caídas antes de usarlas
try:
    engine = create_engine(SQLALCHEMY_DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)
except Exception as e:
    print(f"Error inicializando SQLAlchemy Engine: {e}")
    engine = None

if engine is not None and DB_ENGINE != "mssql":
    @event.listens_for(engine, "connect")
    def _sqlite_pragmas(dbapi_conn, _):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA journal_mode=WAL")
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

# Creador de sesiones para los endpoints
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Clase base para los modelos
Base = declarative_base()


def init_db():
    """Crea las tablas si no existen (necesario en SQLite)."""
    from . import models  # noqa: F401  (registra los modelos en Base)
    Base.metadata.create_all(bind=engine)


# Dependencia para FastAPI (inyecta la sesión de DB en cada request y la cierra al terminar)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
