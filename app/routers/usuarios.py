from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import UsuarioDB
from ..schemas import UsuarioResponse, UsuarioRoleUpdate
from ..dependencies import get_current_user
import bcrypt
import os

router = APIRouter(
    prefix="/usuarios",
    tags=["usuarios"],
    dependencies=[Depends(get_current_user)] # Protegemos todas las rutas
)

def require_ro(user = Depends(get_current_user)):
    if user.get("role") != "RO" and user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para realizar esta acción. Se requiere rol RO."
        )
    return user

@router.get("", response_model=List[UsuarioResponse])
def get_usuarios(db: Session = Depends(get_db), current_user = Depends(require_ro)):
    """Obtiene la lista de todos los usuarios. Solo RO puede hacerlo."""
    usuarios = db.query(UsuarioDB).all()
    return usuarios

@router.put("/{user_id}/rol", response_model=UsuarioResponse)
def update_user_role(user_id: int, role_data: UsuarioRoleUpdate, db: Session = Depends(get_db), current_user = Depends(require_ro)):
    """Cambia el rol de un usuario."""
    usuario = db.query(UsuarioDB).filter(UsuarioDB.id_usuario == user_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    if role_data.rol not in ["Usuario", "RO", "admin"]:
        raise HTTPException(status_code=400, detail="Rol inválido")
        
    usuario.rol = role_data.rol
    db.commit()
    db.refresh(usuario)
    return usuario

@router.post("/{user_id}/reset-password")
def reset_user_password(user_id: int, db: Session = Depends(get_db), current_user = Depends(require_ro)):
    """
    Restablece la contraseña de un usuario a la clave genérica (DEFAULT_PASSWORD del .env)
    y marca requiere_cambio_clave = 1.
    """
    usuario = db.query(UsuarioDB).filter(UsuarioDB.id_usuario == user_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Clave genérica obligatoria
    default_pw = os.getenv("DEFAULT_PASSWORD")
    if not default_pw:
        raise HTTPException(status_code=500, detail="Falta DEFAULT_PASSWORD en la configuración del servidor")
    salt = bcrypt.gensalt()
    hash_pw = bcrypt.hashpw(default_pw.encode('utf-8'), salt)
    
    usuario.password_hash = hash_pw.decode('utf-8')
    usuario.requiere_cambio_clave = True
    
    db.commit()
    return {"message": f"Contraseña de {usuario.correo} restablecida a la genérica."}
