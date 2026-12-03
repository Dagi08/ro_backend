from fastapi import APIRouter, Depends
import os
import json
from pydantic import BaseModel
from typing import List
from app.dependencies import require_admin, get_current_user

router = APIRouter(prefix="/config", tags=["Configuraciones"])

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
AREAS_FILE = os.path.join(DATA_DIR, "areas.json")

class AreasPayload(BaseModel):
    areas: List[str]

def _ensure_areas_file():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(AREAS_FILE):
        with open(AREAS_FILE, "w", encoding="utf-8") as f:
            json.dump(["Recursos Humanos", "Finanzas", "Operaciones", "Tecnología", "Comercial", "Riesgos"], f)

@router.get("/areas", summary="Obtener lista de áreas")
def get_areas(user: dict = Depends(get_current_user)):
    _ensure_areas_file()
    with open(AREAS_FILE, "r", encoding="utf-8") as f:
        areas = json.load(f)
    return areas

@router.post("/areas", summary="Actualizar lista de áreas")
def update_areas(payload: AreasPayload, user: dict = Depends(require_admin)):
    _ensure_areas_file()
    with open(AREAS_FILE, "w", encoding="utf-8") as f:
        json.dump(payload.areas, f)
    return {"message": "Áreas actualizadas exitosamente"}
