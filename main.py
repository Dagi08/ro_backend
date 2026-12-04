import time
import json
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.logger import sys_logger, mask_sensitive_data
from app.routers import auth as auth_router
from app.routers import evdp as evdp_router
from app.routers import config as config_router
from app.routers import usuarios as usuarios_router
from migrate import run as migrate_db

# Al arrancar: crea las tablas y columnas declaradas en app/models.py que falten en la BD
# (nunca borra ni modifica columnas). Así, un campo nuevo no requiere correr scripts a mano.
migrate_db()

# Ensure uploads directory exists
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(
    title="Sistema Riesgo Operacional - MAF",
    description="API para la gestión de riesgos operacionales con autenticación JWT",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ─── Archivos Estáticos ──────────────────────────────────────────────
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# ─── CORS ────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Logging Middleware ──────────────────────────────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # Continuar con el request sin interceptar el body (evita errores ASGI)
    response = await call_next(request)
    
    process_time = time.time() - start_time
    
    # Determinar el nivel del log
    level = "INFO"
    if response.status_code >= 400:
        level = "ERROR"
    elif request.method == "GET" and response.status_code < 400:
        level = "INFO"
        
    log_msg = f"{request.method} {request.url.path} HTTP/{request.scope.get('http_version', '1.1')} | Status={response.status_code} | Time={process_time:.3f}s"
    
    # Loguear con el módulo FastAPI
    logger_ctx = sys_logger.bind(module="FastAPI")
    
    if level == "ERROR":
        logger_ctx.error(log_msg)
    else:
        logger_ctx.info(log_msg)
        
    return response

# ─── Routers ─────────────────────────────────────────────────────────
app.include_router(auth_router.router)
app.include_router(evdp_router.router)
app.include_router(config_router.router)
app.include_router(usuarios_router.router)


@app.get("/", tags=["Root"])
def root():
    return {"message": "API Riesgo Operacional MAF", "status": "ok", "version": "0.1.0"}


@app.get("/health", tags=["Root"])
def health_check():
    return {"status": "healthy", "version": "0.1.0"}
