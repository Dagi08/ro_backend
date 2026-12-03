import csv
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "..", "data")
EVENTS_FILE = os.path.join(DATA_DIR, "events.csv")

FIELDNAMES = [
    # Auto-capturados
    "codigo", "fecha_registro", "usuario", "nombre_completo",
    # Sección 1 — Datos generales
    "fecha_ocurrencia", "fecha_deteccion", "area_unidad", "unidad",
    "proceso_afectado", "lugar",
    # Sección 2 — Descripción
    "descripcion_corta", "descripcion", "tipo_afectacion",
    # Sección 3 — Impacto
    "impacto_economico", "monto_estimado", "tipo_impacto",
    # Sección 4 — Estado
    "estado_actual",
    # Sección 5 — Evidencia
    "contacto", "adjuntos_nota", "archivos",
    # Análisis RO (admin)
    "estado_revision",
    "calificacion_ro", "observaciones_incidente", "tipo_evento_n1", "tipo_evento_n2", "causas",
    "linea_negocio_n1", "linea_negocio_n2", "macroproceso", "proceso", "dueno_proceso",
    "tipo_perdida", "monto_final_validado", "estado_final",
    "asociacion_riesgo_maf", "plan_accion", "analista_ro", "fecha_analisis",
    "usd_monto_perdida_bruta", "usd_tipo_cambio_bruta", "usd_monto_perdida_bruta_pen",
    "usd_monto_recuperado", "usd_tipo_cambio_recuperado", "usd_monto_recuperado_pen",
    "usd_monto_perdida_neta", "usd_monto_perdida_neta_pen",
    "pen_monto_perdida_bruta", "pen_otros_gastos", "pen_monto_recuperado", "pen_monto_perdida_neta"
]

def migrate():
    if not os.path.exists(EVENTS_FILE):
        print("No events file found.")
        return

    with open(EVENTS_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    migrated_count = 0
    for r in rows:
        if r.get("codigo", "").startswith("EVDP-"):
            r["codigo"] = r["codigo"].replace("EVDP-", "INC-")
            migrated_count += 1
        
        # Ensure all new columns exist
        for field in FIELDNAMES:
            if field not in r:
                r[field] = ""

    with open(EVENTS_FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDNAMES)
        w.writeheader()
        w.writerows(rows)
    
    print(f"Migrated {migrated_count} records to INC- prefix. Schema updated.")

if __name__ == "__main__":
    migrate()
