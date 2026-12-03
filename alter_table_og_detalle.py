import pyodbc
from app.database import engine
from sqlalchemy import text

def run_alter():
    print("Starting ALTER TABLE script for OG_Detalle...")
    # Using VARCHAR(MAX) because SQL Server uses VARCHAR(MAX) instead of TEXT for large strings
    query = "ALTER TABLE RO_EVDP_SOLICITUDES ADD OG_Detalle VARCHAR(MAX);"
    
    with engine.begin() as conn:
        try:
            conn.execute(text(query))
            print(f"Success: {query}")
        except Exception as e:
            print(f"Failed (might exist already): {query}\n{e}")
                
if __name__ == '__main__':
    run_alter()
