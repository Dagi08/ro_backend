from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


# Auth Schemas
class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    full_name: str
    username: str
    requiere_cambio_clave: bool = False

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

class UserInfo(BaseModel):
    username: str
    full_name: str
    role: str


# Users CRUD Schemas
class UsuarioBase(BaseModel):
    correo: EmailStr
    nombre_completo: str
    cargo: Optional[str] = None
    area: Optional[str] = None
    rol: str = "Usuario"

class UsuarioCreate(UsuarioBase):
    pass # La contraseña genérica se asume en el backend

class UsuarioUpdate(BaseModel):
    correo: Optional[EmailStr] = None
    nombre_completo: Optional[str] = None
    cargo: Optional[str] = None
    area: Optional[str] = None
    rol: Optional[str] = None
    activo: Optional[bool] = None

class UsuarioRoleUpdate(BaseModel):
    rol: str

class UsuarioResponse(UsuarioBase):
    id_usuario: int
    requiere_cambio_clave: bool
    activo: bool
    fecha_creacion: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Password Management Schemas
class PasswordChangeRequest(BaseModel):
    current_password: Optional[str] = None # Opcional porque si es su primer ingreso no se pide
    new_password: str = Field(..., min_length=8)
