# ro_Backend — Riesgo Operacional MAF

API REST (FastAPI + SQLAlchemy) del sistema de Registro y Captura de Eventos de Pérdida (EVDP).
Funciona con **SQLite** en local o con **SQL Server** en el entorno corporativo.

## Requisitos

- Python 3.11+ (probado con 3.14)
- Para SQL Server: *ODBC Driver 17 for SQL Server* y `pyodbc`

## Puesta en marcha

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

copy .env.example .env      # y completar los valores
fastapi dev main.py          # o: py -m uvicorn main:app --reload --host 0.0.0.0 --port 8003
```

Documentación interactiva: `http://localhost:8003/docs`

## Configuración (`.env`)

El archivo `.env` **no se versiona**. Usa `.env.example` como plantilla.

| Variable | Uso |
| --- | --- |
| `DB_ENGINE` | `sqlite` (local, por defecto) o `mssql` (corporativo) |
| `DB_SERVER` | Instancia de SQL Server (obligatoria con `mssql`) |
| `DB_NAME` | Base de datos de SQL Server (obligatoria con `mssql`) |
| `DB_DRIVER` | Driver ODBC (por defecto `ODBC Driver 17 for SQL Server`) |
| `JWT_SECRET_KEY` | Clave para firmar los tokens de sesión (obligatoria) |
| `DEFAULT_PASSWORD` | Clave genérica al crear/resetear usuarios |
| `USERS_EXCEL_PATH` | Ruta del Excel de usuarios (solo `import_excel.py`) |
| `RO_ADMIN_EMAIL` | Correo que recibe el rol RO al importar usuarios (solo `import_excel.py`) |

## Estructura

```
app/
  auth.py            JWT y hash de contraseñas
  database.py        Conexión SQLite / SQL Server
  models.py          Tablas RO_USUARIOS, RO_EVDP_SOLICITUDES, RO_EVDP_ADJUNTOS
  routers/
    auth.py          /auth  (login, me, change-password)
    evdp.py          /evdp  (registro, listado, detalle, adjuntos, análisis RO)
    usuarios.py      /usuarios
    config.py        /config (áreas)
alter_table_*.py     Migraciones de columnas nuevas
main.py              App FastAPI
```

## Migraciones

`init_db()` crea las tablas si no existen, pero **no agrega columnas** a tablas existentes.
Después de actualizar el código, ejecutar los scripts de migración. Cada uno omite las columnas que ya existan, así que se pueden correr más de una vez:

```bash
python alter_table_plan_accion.py
python alter_table_analisis_ro.py
```

Con SQL Server, definir antes `DB_ENGINE=mssql` en el `.env`.

---

## Historial de cambios

### Análisis RO — Evento de Pérdida

#### Columnas nuevas en `RO_EVDP_SOLICITUDES`

**Plan de acción** (`alter_table_plan_accion.py`)

| Columna | Tipo | Campo API | Descripción |
| --- | --- | --- | --- |
| `Plan_Accion` *(ya existía)* | VARCHAR(100) | `plan_accion` | Ahora guarda el **código** del plan de acción |
| `Plan_Descripcion` | VARCHAR(MAX) / TEXT | `plan_descripcion` | Descripción del plan |
| `Plan_Responsable` | VARCHAR(200) | `plan_responsable` | Responsable del área |
| `Plan_Fecha_Implementacion` | VARCHAR(20) | `plan_fecha_implementacion` | Fecha de implementación (`YYYY-MM-DD`) |

**Campos que el front enviaba y no se guardaban** (`alter_table_analisis_ro.py`)

| Columna | Tipo | Campo API | Descripción |
| --- | --- | --- | --- |
| `Jefe_Nombre` | VARCHAR(200) | `jefe_nombre` | Jefe / Gerente del área |
| `Jefe_Cargo` | VARCHAR(200) | `jefe_cargo` | Cargo del jefe / gerente |
| `Factor_Riesgo` | VARCHAR(200) | `factor_riesgo` | Factor de riesgo operacional |
| `Estado_Evento` | VARCHAR(50) | `estado_evento` | `Abierto` / `Cerrado` (proceso de recuperación) |
| `Descripcion_Recupero` | VARCHAR(MAX) / TEXT | `descripcion_recupero` | Solo se guarda si `estado_evento = Abierto` |
| `Codigo_Riesgo` | VARCHAR(50) | `codigo_riesgo` | Se guarda en mayúsculas (ej. `RSK00066`) |
| `Tipo_Afectacion_Riesgo` | VARCHAR(50) | `tipo_afectacion_riesgo` | `Simple` / `Múltiple` |
| `Nivel_Exposicion` | VARCHAR(20) | `nivel_exposicion` | `Bajo` / `Medio` / `Alto` / `Extremo` |

`DATABASE/create_tables.sql` también se actualizó con estas columnas.

#### Cambios en `PUT /evdp/{codigo}/analysis`

- Acepta, guarda y devuelve (en `GET /evdp/{codigo}` y en los listados) todos los campos de las tablas anteriores.
- Para `calificacion_ro = "Evento de Pérdida"` son obligatorios: `tipo_evento_n1`, `causas`, `linea_negocio_n1`, `macroproceso`, `proceso`, `tipo_perdida` y `plan_accion`. Si falta alguno, responde **400**.
- La respuesta devuelve el **código nuevo** (`EVP-xxxx` / `INC-xxxx`). Antes devolvía el `SOL-xxxx` original.

#### Qué hace el endpoint al guardar

1. Valida los campos obligatorios.
2. Renombra el código `SOL-` → `EVP-` (Evento de Pérdida) o `INC-` (Incidente) y actualiza los adjuntos.
3. Marca `Estado_Revision = "Finalizado"`.
4. Guarda todos los campos del análisis e importes.
5. Registra `Analista_RO` (nombre del analista) y `Fecha_Analisis`.

### Seguridad

- La instancia y la base de SQL Server, la clave JWT, la clave genérica y los datos de `import_excel.py` se **movieron a `.env`**. Antes estaban escritos en `database.py`, `auth.py`, `usuarios.py`, `fix_hash.py` e `import_excel.py`.
- `.gitignore` excluye `.env`, `.venv/`, la BD SQLite (`*.db`), `logs/`, `uploads/` y `data/events.csv`.

### Pendientes conocidos

- `monto_final_validado` y `estado_final` no tienen campo en el front: se guardan vacíos en cada análisis.
- `GET /evdp/stats/summary` cuenta como "cerrados" los registros con `estado_final = "Cerrado"`, que nunca se llena. Debería usar `estado_evento`.
- El prefijo del código solo cambia si empieza con `SOL-`: reclasificar un `INC-` como Evento de Pérdida lo deja como `INC-`.
