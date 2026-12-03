import os
import bcrypt
import urllib
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

pwd = os.environ["DEFAULT_PASSWORD"].encode()
salt = bcrypt.gensalt()
hashed = bcrypt.hashpw(pwd, salt).decode('utf-8')
print('Hash real generado:', hashed)

SERVER = os.environ["DB_SERVER"]
DATABASE = os.environ["DB_NAME"]
DRIVER = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
connection_string = f'Driver={{{DRIVER}}};Server={SERVER};Database={DATABASE};Trusted_Connection=yes;'
params = urllib.parse.quote_plus(connection_string)
engine = create_engine(f'mssql+pyodbc:///?odbc_connect={params}')

with engine.begin() as conn:
    conn.execute(text(f"UPDATE RO_USUARIOS SET Password_Hash='{hashed}'"))
print('Base de datos actualizada con hash real validado por bcrypt')
