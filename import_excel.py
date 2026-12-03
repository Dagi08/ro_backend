import os
import pandas as pd
from sqlalchemy import create_engine, text
import urllib
import bcrypt
from dotenv import load_dotenv

load_dotenv()

# 1. Rutas y Configuración
EXCEL_PATH = os.environ["USERS_EXCEL_PATH"]
SERVER = os.environ["DB_SERVER"]
DATABASE = os.environ["DB_NAME"]
DRIVER = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
RO_ADMIN_EMAIL = os.environ["RO_ADMIN_EMAIL"].strip().lower()

# Hash de la contraseña genérica (DEFAULT_PASSWORD del .env)
DEFAULT_PASSWORD_HASH = bcrypt.hashpw(os.environ["DEFAULT_PASSWORD"].encode(), bcrypt.gensalt()).decode()

# 2. Conexión a la BD
connection_string = f"Driver={{{DRIVER}}};Server={SERVER};Database={DATABASE};Trusted_Connection=yes;"
params = urllib.parse.quote_plus(connection_string)
engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")

# 3. Leer Excel
print(f"Leyendo Excel desde: {EXCEL_PATH}")
df = pd.read_excel(EXCEL_PATH)
print(f"Total de registros encontrados: {len(df)}")

# Mapear columnas del Excel (Correo, Nombres y Apellidos, Cargo, Área)
# a las columnas de la tabla RO_USUARIOS
df = df.rename(columns={
    "Correo": "Correo",
    "Nombres y Apellidos": "Nombre_Completo",
    "Cargo": "Cargo",
    "Área": "Area"
})

# Llenar nulos en Cargo y Area si hubiese
df["Cargo"] = df["Cargo"].fillna("")
df["Area"] = df["Area"].fillna("")

# 4. Agregar columnas técnicas
df["Password_Hash"] = DEFAULT_PASSWORD_HASH
df["Requiere_Cambio_Clave"] = True
df["Activo"] = True

# Asignar Rol: RO solo a RO_ADMIN_EMAIL (.env), Usuario a los demás
df["Rol"] = df["Correo"].apply(lambda email: "RO" if str(email).strip().lower() == RO_ADMIN_EMAIL else "Usuario")

# Filtrar solo correos válidos para evitar basuras del excel
df = df[df["Correo"].notna() & (df["Correo"] != "")]

# 5. Crear tabla (Si no existe, la crea. Si existe, la borramos y recreamos según la solicitud de empezar de cero)
with engine.begin() as conn:
    print("Limpiando tabla antigua si existe...")
    conn.execute(text("IF OBJECT_ID('dbo.RO_USUARIOS', 'U') IS NOT NULL DROP TABLE dbo.RO_USUARIOS;"))
    
    print("Creando estructura de tabla RO_USUARIOS...")
    create_table_sql = """
    CREATE TABLE dbo.RO_USUARIOS (
        ID_Usuario INT IDENTITY(1,1) PRIMARY KEY,
        Correo VARCHAR(150) NOT NULL UNIQUE,
        Nombre_Completo VARCHAR(200) NOT NULL,
        Cargo VARCHAR(100) NULL,
        Area VARCHAR(100) NULL,
        Password_Hash VARCHAR(255) NOT NULL,
        Rol VARCHAR(50) NOT NULL DEFAULT 'Usuario',
        Requiere_Cambio_Clave BIT NOT NULL DEFAULT 1,
        Activo BIT NOT NULL DEFAULT 1,
        Fecha_Creacion DATETIME DEFAULT GETDATE(),
        Fecha_Actualizacion DATETIME DEFAULT GETDATE()
    );
    """
    conn.execute(text(create_table_sql))

# 6. Insertar Data (usando to_sql a una tabla temporal y luego INSERT para asegurar IDENTITY u opcionalmente directo)
print("Insertando registros en RO_USUARIOS...")
df.to_sql("RO_USUARIOS", con=engine, if_exists="append", index=False)

print("¡Importación exitosa! Todos los usuarios han sido migrados al SQL Server.")
