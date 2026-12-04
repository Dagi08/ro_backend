"""
Crea (o reactiva) un usuario con rol RO para poder entrar en una base nueva.

La contraseña inicial es DEFAULT_PASSWORD del .env; el sistema pide cambiarla
en el primer ingreso.

Uso (desde la carpeta del backend, después de `python migrate.py`):
    python create_admin.py correo@empresa.com "Nombre Apellido"
"""
import os
import sys

import bcrypt
from dotenv import load_dotenv

from app.database import SessionLocal
from app.models import UsuarioDB

load_dotenv()


def main() -> None:
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    correo = sys.argv[1].strip().lower()
    nombre = sys.argv[2].strip()
    password = os.getenv("DEFAULT_PASSWORD")
    if not password:
        sys.exit("Falta DEFAULT_PASSWORD en el archivo .env")

    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    db = SessionLocal()
    try:
        user = db.query(UsuarioDB).filter(UsuarioDB.correo == correo).first()
        if user:
            user.rol = "RO"
            user.activo = True
            user.password_hash = password_hash
            user.requiere_cambio_clave = True
            accion = "actualizado"
        else:
            db.add(UsuarioDB(
                correo=correo,
                nombre_completo=nombre,
                rol="RO",
                password_hash=password_hash,
                requiere_cambio_clave=True,
                activo=True,
            ))
            accion = "creado"
        db.commit()
        print(f"Usuario RO {accion}: {correo}. Contraseña inicial: la de DEFAULT_PASSWORD (se pedirá cambiarla).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
