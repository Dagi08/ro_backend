"""
dependencies.py — Dependencias compartidas de autenticación
"""
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.auth import decode_token, get_user
from app.database import get_db

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> dict:
    """Retorna el usuario autenticado a partir del JWT Bearer token."""
    token_data = decode_token(credentials.credentials)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_db = get_user(db, token_data.username)
    if not user_db:
        raise HTTPException(status_code=404, detail="Usuario no encontrado o inactivo")
    
    # Mapeamos el modelo SQLAlchemy a un dict para compatibilidad con código existente
    return {
        "id_usuario": user_db.id_usuario,
        "username": user_db.correo,
        "full_name": user_db.nombre_completo,
        "role": user_db.rol,
        "requiere_cambio_clave": user_db.requiere_cambio_clave
    }


async def require_admin(user: dict = Depends(get_current_user)) -> dict:
    """Restringe el acceso solo a usuarios con rol 'admin'."""
    if user.get("role") not in ("admin", "RO", "Administrador RO"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso restringido al equipo de Riesgo Operacional",
        )
    return user
