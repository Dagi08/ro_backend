# ro_Backend — Riesgo Operacional MAF

API REST (FastAPI + SQLAlchemy) del sistema de Registro y Captura de Eventos de Pérdida (EVDP).
Funciona con **SQLite** en local o con **SQL Server** en el entorno corporativo.

## Requisitos

- Python 3.11+ (probado con 3.14)
- Para SQL Server: *ODBC Driver 17 for SQL Server* y `pyodbc`

## Puesta en marcha (PC nueva)

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

1. Completar el `.env` (ver tabla abajo). Mínimo: `JWT_SECRET_KEY` y `DEFAULT_PASSWORD`.
2. Levantar el back:
   ```bash
   py -m uvicorn main:app --reload --host 0.0.0.0 --port 8003
   ```
   Al arrancar se crean solas las tablas y columnas que falten.
3. **Solo si la base está vacía:** crear el primer usuario analista. Entra con la clave de `DEFAULT_PASSWORD` y el sistema le pide cambiarla.
   ```bash
   python create_admin.py correo@empresa.com "Nombre Apellido"
   ```

API: `http://localhost:8003` · Documentación: `http://localhost:8003/docs`

## Campos nuevos en la base

No hay que correr scripts. Para agregar un campo:

1. Declararlo en `app/models.py`.
2. Reiniciar el back (con `--reload` se reinicia solo al guardar el archivo).

Al arrancar, el back agrega a la base las columnas que falten. Si en `models.py` se agranda un texto (ej. `String(10)` → `String(30)`), en SQL Server también amplía la columna. Nunca borra columnas, ni las achica ni les cambia el tipo.

> En **SQL Server**, el usuario de la conexión necesita permiso `ALTER` sobre las tablas. Si no lo tiene, un DBA puede ver qué falta con `python migrate.py --dry-run` y aplicarlo con `python migrate.py`.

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
migrate.py           Crea tablas/columnas faltantes (se ejecuta al arrancar)
create_admin.py      Crea el primer usuario RO en una base vacía
main.py              App FastAPI
```

---

## Historial de cambios

### Dashboard — resumen (`GET /evdp/stats/summary`)

Cuenta por `Estado_Revision`: **Pendientes** = `Pendiente`, **En Análisis** = `En Proceso` (borrador autoguardado), **Casos Cerrados** = `Finalizado`. Antes usaba `estado_final`, que nunca se llena, y los cerrados salían siempre en 0.

### Registro consolidado (RO)

| Endpoint | Descripción |
| --- | --- |
| `GET /evdp/consolidado?clasificacion=...&page=N` | Página de 20 registros de `Evento de Pérdida` o `Incidente`. Devuelve `{items, total, page, pages, page_size}` |
| `GET /evdp/consolidado/export` | Excel `.xlsx` con los mismos filtros. Sin `clasificacion`, genera una hoja por tipo |

- Filtros opcionales: `mes` (1-12), `anio`, `tipo_evento_n1`, `tipo_evento_n2` y `estado` (`Abierto` / `Cerrado`).
- Mes y año se aplican sobre la **fecha de registro**.
- Orden: del más reciente al más antiguo.
- Solo incluye registros ya clasificados por RO. Solo el rol RO puede usarlo (403 para Usuario).
- Nueva dependencia: `openpyxl`.

### Análisis RO — Evento de Pérdida

#### Columnas nuevas en `RO_EVDP_SOLICITUDES`

**Plan de acción**

| Columna | Tipo | Campo API | Descripción |
| --- | --- | --- | --- |
| `Plan_Accion` *(ya existía)* | VARCHAR(100) | `plan_accion` | Código correlativo del plan (`PA-0001`, `PA-0002`, …) |
| `Plan_Descripcion` | VARCHAR(MAX) / TEXT | `plan_descripcion` | Descripción del plan |
| `Plan_Responsable` | VARCHAR(200) | `plan_responsable` | Responsable del área |
| `Plan_Area` | VARCHAR(150) | `plan_area` | Área responsable |
| `Plan_Unidad` | VARCHAR(150) | `plan_unidad` | Unidad dentro del área |
| `Plan_Fecha_Implementacion` | VARCHAR(20) | `plan_fecha_implementacion` | Fecha de implementación (`YYYY-MM-DD`) |
| `Plan_Estado` | VARCHAR(50) | `plan_estado` | `Implementado` / `Pendiente` / `En Proceso` / `Vencido` |

Para Evento de Pérdida, todos los campos del plan son obligatorios.

**Campos que el front enviaba y no se guardaban**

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
- El prefijo del código solo cambia si empieza con `SOL-`: reclasificar un `INC-` como Evento de Pérdida lo deja como `INC-`.
