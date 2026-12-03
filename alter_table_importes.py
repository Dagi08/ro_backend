import pyodbc
from app.database import engine

def run_alter():
    print("Starting ALTER TABLE script...")
    queries = [
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD MB_Moneda VARCHAR(50);",
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD MB_Simbolo VARCHAR(10);",
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD MB_Monto VARCHAR(50);",
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD MB_TC VARCHAR(50);",
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD MB_Soles VARCHAR(50);",
        
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD MR_Moneda VARCHAR(50);",
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD MR_Simbolo VARCHAR(10);",
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD MR_Monto VARCHAR(50);",
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD MR_TC VARCHAR(50);",
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD MR_Soles VARCHAR(50);",
        
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD OG_Moneda VARCHAR(50);",
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD OG_Simbolo VARCHAR(10);",
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD OG_Monto VARCHAR(50);",
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD OG_TC VARCHAR(50);",
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD OG_Soles VARCHAR(50);",
        
        "ALTER TABLE RO_EVDP_SOLICITUDES ADD Neta_Soles VARCHAR(50);"
    ]
    
    from sqlalchemy import text
    with engine.begin() as conn:
        for q in queries:
            try:
                conn.execute(text(q))
                print(f"Success: {q}")
            except Exception as e:
                print(f"Failed (might exist already): {q}\n{e}")
                
if __name__ == '__main__':
    run_alter()
