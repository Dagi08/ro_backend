import sys
import os
import json
from loguru import logger

LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "app.log")

# Limpiar configuración por defecto
logger.remove()

# Formato: [2026-06-09 16:22:37 INFO] [Módulo] Mensaje
LOG_FORMAT = "[<green>{time:YYYY-MM-DD HH:mm:ss}</green> <level>{level: <4}</level>] [<cyan>{extra[module]}</cyan>] <level>{message}</level>"
FILE_FORMAT = "[{time:YYYY-MM-DD HH:mm:ss} {level: <4}] [{extra[module]}] {message}"

# Consola
logger.add(sys.stdout, format=LOG_FORMAT, level="INFO", colorize=True)

# Archivo con rotación
logger.add(
    LOG_FILE,
    format=FILE_FORMAT,
    level="INFO",
    rotation="00:00",      # Rotar a medianoche todos los días
    retention="30 days",   # Retener últimos 30 días
    compression="zip",     # Comprimir archivos antiguos
    enqueue=True           # Operaciones seguras en concurrencia (FastAPI async)
)

# Bind por defecto para que no falle si no se pasa module
sys_logger = logger.bind(module="App")

def mask_sensitive_data(data: dict) -> dict:
    """Enmascara campos sensibles recursivamente antes de loguear."""
    if not isinstance(data, dict):
        return data
    
    masked_data = data.copy()
    sensitive_keys = ["password", "token", "access_token", "secret", "clave", "contrasena"]
    
    for key, value in masked_data.items():
        if isinstance(value, dict):
            masked_data[key] = mask_sensitive_data(value)
        elif any(s_key in key.lower() for s_key in sensitive_keys):
            masked_data[key] = "******"
            
    return masked_data
