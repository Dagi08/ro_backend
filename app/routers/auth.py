from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from datetime import timedelta
from app.schemas import LoginRequest, TokenResponse, UserInfo
from app.auth import (
    authenticate_user,
    create_access_token,
    decode_token,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from app.logger import sys_logger
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_password_hash, validate_password_owasp

router = APIRouter(prefix="/auth", tags=["Autenticación"])
security = HTTPBearer()


@router.post("/login", response_model=TokenResponse, summary="Iniciar sesión")
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    """
    Autentica un usuario validando contra la BD SQL Server.
    """
    # Log del inicio de la transacción (emulando lo que pidió el usuario)
    import json
    safe_body = json.dumps({"username": credentials.username, "password": "******"})
    sys_logger.bind(module="Auth").info(f"Procesando login | body={safe_body}")

    user_db = authenticate_user(db, credentials.username, credentials.password)
    if not user_db:
        sys_logger.bind(module="Auth").warning(f"Intento de inicio de sesión fallido | body={safe_body}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        data={"sub": user_db.correo, "role": user_db.rol},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    sys_logger.bind(module="Auth").info(f"Inicio de sesión exitoso: {user_db.correo} ({user_db.rol})")

    return TokenResponse(
        access_token=access_token,
        role=user_db.rol,
        full_name=user_db.nombre_completo,
        username=user_db.correo,
        requiere_cambio_clave=user_db.requiere_cambio_clave
    )


@router.get("/me", response_model=UserInfo, summary="Obtener usuario actual")
def get_me(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    """Obtiene los datos del usuario logueado usando el token."""
    token_data = decode_token(credentials.credentials)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    from app.auth import get_user
    user_db = get_user(db, token_data.username)
    if not user_db:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    return UserInfo(
        username=user_db.correo,
        full_name=user_db.nombre_completo,
        role=user_db.rol,
    )


from app.schemas import PasswordChangeRequest
from app.dependencies import get_current_user

@router.post("/change-password", summary="Cambiar contraseña de usuario")
def change_password(
    req: PasswordChangeRequest, 
    user: dict = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """
    Permite cambiar la contraseña de un usuario.
    Flujo: 
    - Si Requiere_Cambio_Clave = 1, no exige la contraseña actual.
    - Si Requiere_Cambio_Clave = 0, exige la contraseña actual (current_password).
    """
    from app.auth import get_user, verify_password

    user_db = get_user(db, user["username"])
    if not user_db:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    # Si NO es primer ingreso, exige la password actual
    if not user_db.requiere_cambio_clave:
        if not req.current_password:
            raise HTTPException(status_code=400, detail="Debe proporcionar su contraseña actual")
        if not verify_password(req.current_password, user_db.password_hash):
            raise HTTPException(status_code=401, detail="La contraseña actual es incorrecta")

    # Validación OWASP
    if not validate_password_owasp(req.new_password):
        raise HTTPException(status_code=400, detail="La nueva contraseña no cumple con los requisitos de seguridad (OWASP Top 10)")

    # Actualizar la clave
    user_db.password_hash = get_password_hash(req.new_password)
    user_db.requiere_cambio_clave = False
    
    db.commit()
    sys_logger.bind(module="Auth").info(f"Contraseña actualizada exitosamente: {user_db.correo}")
    return {"message": "Contraseña actualizada exitosamente"}
