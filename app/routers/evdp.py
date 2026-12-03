import os
import base64
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, status, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models import EvdpSolicitudDB, EvdpAdjuntoDB

router = APIRouter(prefix="/evdp", tags=["Eventos de Pérdida"])

# ── Modelos Pydantic ──────────────────────────────────────────────────
class EVDPCreate(BaseModel):
    fecha_ocurrencia:  str
    fecha_deteccion:   str
    area_unidad:       str
    unidad:            Optional[str] = ""
    proceso_afectado:  str
    lugar:             Optional[str] = ""
    descripcion_corta: str
    descripcion:       str
    tipo_afectacion:   Optional[str] = ""
    impacto_economico: str
    monto_estimado:    Optional[str] = ""
    contacto:          str
    adjuntos_nota:     Optional[str] = ""

class EVDPAnalysis(BaseModel):
    calificacion_ro:       str
    fecha_ocurrencia:      Optional[str] = ""
    fecha_deteccion:       Optional[str] = ""
    fecha_contable:        Optional[str] = ""
    nombre_cta_contable:   Optional[str] = ""
    cta_contable:          Optional[str] = ""
    observaciones_incidente: Optional[str] = ""
    tipo_evento_n1:        Optional[str] = ""
    tipo_evento_n2:        Optional[str] = ""
    causas:                Optional[str] = ""
    linea_negocio_n1:      Optional[str] = ""
    linea_negocio_n2:      Optional[str] = ""
    macroproceso:          Optional[str] = ""
    proceso:               Optional[str] = ""
    dueno_proceso:         Optional[str] = ""
    tipo_perdida:          Optional[str] = ""
    monto_final_validado:  Optional[str] = ""
    estado_final:          Optional[str] = ""
    asociacion_riesgo_maf: Optional[str] = ""
    plan_accion:           Optional[str] = ""  # Código correlativo del plan de acción (PA-0001, PA-0002, ...)
    plan_descripcion:      Optional[str] = ""
    plan_responsable:      Optional[str] = ""
    plan_area:             Optional[str] = ""
    plan_unidad:           Optional[str] = ""
    plan_fecha_implementacion: Optional[str] = ""
    plan_estado:           Optional[str] = ""  # Implementado | Pendiente | En Proceso | Vencido
    
    # Textos Editables
    descripcion_corta:     Optional[str] = ""
    descripcion:           Optional[str] = ""
    jefe_nombre:           Optional[str] = ""
    jefe_cargo:            Optional[str] = ""
    factor_riesgo:         Optional[str] = ""
    
    # Identificación de Riesgos
    codigo_riesgo:            Optional[str] = ""
    tipo_afectacion_riesgo:   Optional[str] = ""
    nivel_exposicion:         Optional[str] = ""

    # Proceso de Recuperación
    estado_evento:            Optional[str] = ""
    descripcion_recupero:     Optional[str] = ""

    # Importes
    mb_moneda: Optional[str] = ""
    mb_simbolo: Optional[str] = ""
    mb_monto: Optional[str] = ""
    mb_tc: Optional[str] = ""
    mb_soles: Optional[str] = ""

    mr_moneda: Optional[str] = ""
    mr_simbolo: Optional[str] = ""
    mr_monto: Optional[str] = ""
    mr_tc: Optional[str] = ""
    mr_soles: Optional[str] = ""

    og_moneda: Optional[str] = ""
    og_simbolo: Optional[str] = ""
    og_monto: Optional[str] = ""
    og_tc: Optional[str] = ""
    og_soles: Optional[str] = ""
    og_detalle: Optional[str] = ""

    neta_soles: Optional[str] = ""

# ── Helpers ───────────────────────────────────────────────────────────
def _generate_code(db: Session) -> str:
    count = db.query(EvdpSolicitudDB).count()
    return f"SOL-{count + 1:04d}"


def serialize_solicitud(s: EvdpSolicitudDB) -> dict:
    return {
        "codigo": s.codigo,
        "fecha_registro": s.fecha_registro.strftime("%Y-%m-%d %H:%M:%S") if s.fecha_registro else "",
        "usuario": s.usuario,
        "nombre_completo": s.nombre_completo,
        "fecha_ocurrencia": s.fecha_ocurrencia,
        "fecha_deteccion": s.fecha_deteccion,
        "fecha_contable": s.fecha_contable,
        "nombre_cta_contable": s.nombre_cta_contable,
        "cta_contable": s.cta_contable,
        "area_unidad": s.area_unidad,
        "unidad": s.unidad,
        "proceso_afectado": s.proceso_afectado,
        "lugar": s.lugar,
        "descripcion_corta": s.descripcion_corta,
        "descripcion": s.descripcion,
        "tipo_afectacion": s.tipo_afectacion,
        "impacto_economico": s.impacto_economico,
        "monto_estimado": s.monto_estimado,
        "tipo_impacto": s.tipo_impacto.split("|") if s.tipo_impacto else [],
        "estado_actual": s.estado_actual,
        "contacto": s.contacto,
        "adjuntos_nota": s.adjuntos_nota,
        "estado_revision": s.estado_revision,
        "calificacion_ro": s.calificacion_ro,
        "observaciones_incidente": s.observaciones_incidente,
        "tipo_evento_n1": s.tipo_evento_n1,
        "tipo_evento_n2": s.tipo_evento_n2,
        "causas": s.causas,
        "linea_negocio_n1": s.linea_negocio_n1,
        "linea_negocio_n2": s.linea_negocio_n2,
        "macroproceso": s.macroproceso,
        "proceso": s.proceso,
        "dueno_proceso": s.dueno_proceso,
        "tipo_perdida": s.tipo_perdida,
        "monto_final_validado": s.monto_final_validado,
        "estado_final": s.estado_final,
        "asociacion_riesgo_maf": s.asociacion_riesgo_maf,
        "plan_accion": s.plan_accion,
        "plan_descripcion": s.plan_descripcion,
        "plan_responsable": s.plan_responsable,
        "plan_area": s.plan_area,
        "plan_unidad": s.plan_unidad,
        "plan_fecha_implementacion": s.plan_fecha_implementacion,
        "plan_estado": s.plan_estado,
        "jefe_nombre": s.jefe_nombre,
        "jefe_cargo": s.jefe_cargo,
        "factor_riesgo": s.factor_riesgo,
        "estado_evento": s.estado_evento,
        "descripcion_recupero": s.descripcion_recupero,
        "codigo_riesgo": s.codigo_riesgo,
        "tipo_afectacion_riesgo": s.tipo_afectacion_riesgo,
        "nivel_exposicion": s.nivel_exposicion,
        "analista_ro": s.analista_ro,
        "fecha_analisis": s.fecha_analisis,
        "mb_moneda": s.mb_moneda,
        "mb_simbolo": s.mb_simbolo,
        "mb_monto": s.mb_monto,
        "mb_tc": s.mb_tc,
        "mb_soles": s.mb_soles,
        "mr_moneda": s.mr_moneda,
        "mr_simbolo": s.mr_simbolo,
        "mr_monto": s.mr_monto,
        "mr_tc": s.mr_tc,
        "mr_soles": s.mr_soles,
        "og_moneda": s.og_moneda,
        "og_simbolo": s.og_simbolo,
        "og_monto": s.og_monto,
        "og_tc": s.og_tc,
        "og_soles": s.og_soles,
        "og_detalle": s.og_detalle,
        "neta_soles": s.neta_soles
    }

# ── Endpoints ─────────────────────────────────────────────────────────

@router.post("/", summary="Registrar nuevo evento de pérdida")
def create_event(payload: EVDPCreate, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    codigo = _generate_code(db)
    
    nuevo_evento = EvdpSolicitudDB(
        codigo=codigo,
        usuario=user.get("username"),
        nombre_completo=user.get("full_name"),
        fecha_ocurrencia=payload.fecha_ocurrencia,
        fecha_deteccion=payload.fecha_deteccion,
        area_unidad=payload.area_unidad,
        unidad=payload.unidad or "",
        proceso_afectado=payload.proceso_afectado,
        lugar=payload.lugar or "",
        descripcion_corta=payload.descripcion_corta,
        descripcion=payload.descripcion,
        tipo_afectacion=payload.tipo_afectacion or "",
        impacto_economico=payload.impacto_economico,
        monto_estimado=payload.monto_estimado or "",
        tipo_impacto="",
        estado_actual="En análisis",
        contacto=payload.contacto,
        adjuntos_nota=payload.adjuntos_nota or "",
        estado_revision="Pendiente"
    )
    
    db.add(nuevo_evento)
    db.commit()
    return {"codigo": codigo, "message": "Evento registrado exitosamente"}


@router.post("/{codigo}/upload", summary="Subir archivo adjunto en Base64")
async def upload_file(codigo: str, file: UploadFile = File(...), db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    solicitud = db.query(EvdpSolicitudDB).filter(EvdpSolicitudDB.codigo == codigo).first()
    if not solicitud:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    
    if user.get("role") not in ("admin", "RO", "Administrador RO") and solicitud.usuario != user.get("username"):
        raise HTTPException(status_code=403, detail="Sin permisos para modificar este evento")
    
    # Leer contenido del archivo
    contenido = await file.read()
    b64_str = base64.b64encode(contenido).decode('utf-8')
    
    adjunto = EvdpAdjuntoDB(
        codigo_solicitud=codigo,
        nombre_archivo=file.filename,
        tipo_mime=file.content_type or "application/octet-stream",
        contenido_base64=b64_str
    )
    db.add(adjunto)
    db.commit()
    
    return {"message": "Archivo subido correctamente", "filename": file.filename}


@router.get("/", summary="Listar todos los eventos (admin)")
def list_all_events(db: Session = Depends(get_db), user: dict = Depends(require_admin)):
    solicitudes = db.query(EvdpSolicitudDB).order_by(EvdpSolicitudDB.fecha_registro.desc()).all()
    return [serialize_solicitud(s) for s in solicitudes]


@router.get("/my", summary="Mis eventos registrados")
def list_my_events(db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    solicitudes = db.query(EvdpSolicitudDB).filter(EvdpSolicitudDB.usuario == user.get("username")).order_by(EvdpSolicitudDB.fecha_registro.desc()).all()
    return [serialize_solicitud(s) for s in solicitudes]


@router.get("/{codigo}", summary="Detalle de un evento (Incluye adjuntos)")
def get_event(codigo: str, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    solicitud = db.query(EvdpSolicitudDB).filter(EvdpSolicitudDB.codigo == codigo).first()
    if not solicitud:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
        
    if user.get("role") not in ("admin", "RO", "Administrador RO") and solicitud.usuario != user.get("username"):
        raise HTTPException(status_code=403, detail="Sin permisos para ver este evento")
        
    result = serialize_solicitud(solicitud)
    
    # Traer adjuntos (con la data base64)
    adjuntos = db.query(EvdpAdjuntoDB).filter(EvdpAdjuntoDB.codigo_solicitud == codigo).all()
    result["archivos_base64"] = []
    for a in adjuntos:
        result["archivos_base64"].append({
            "nombre": a.nombre_archivo,
            "mime": a.tipo_mime,
            "data": a.contenido_base64
        })
        
    return result


@router.put("/{codigo}/analysis", summary="Agregar análisis RO (admin)")
def add_analysis(
    codigo: str,
    payload: EVDPAnalysis,
    db: Session = Depends(get_db),
    user: dict = Depends(require_admin),
):
    solicitud = db.query(EvdpSolicitudDB).filter(EvdpSolicitudDB.codigo == codigo).first()
    if not solicitud:
        raise HTTPException(status_code=404, detail="Evento no encontrado")

    if payload.calificacion_ro == "Evento de Pérdida":
        required = [
            payload.tipo_evento_n1, payload.causas, payload.linea_negocio_n1,
            payload.macroproceso, payload.proceso, payload.tipo_perdida,
            payload.plan_accion, payload.plan_descripcion, payload.plan_responsable,
            payload.plan_area, payload.plan_unidad, payload.plan_fecha_implementacion,
            payload.plan_estado,
        ]
        if any(not x for x in required):
            raise HTTPException(status_code=400, detail="Faltan campos obligatorios para Evento de Pérdida")

    if payload.fecha_ocurrencia:
        solicitud.fecha_ocurrencia = payload.fecha_ocurrencia
    if payload.fecha_deteccion:
        solicitud.fecha_deteccion = payload.fecha_deteccion
    if payload.fecha_contable is not None:
        solicitud.fecha_contable = payload.fecha_contable
    if payload.nombre_cta_contable is not None:
        solicitud.nombre_cta_contable = payload.nombre_cta_contable
    if payload.cta_contable is not None:
        solicitud.cta_contable = payload.cta_contable

    if solicitud.codigo.startswith("SOL-"):
        new_prefix = "INC" if payload.calificacion_ro == "Incidente" else "EVP"
        new_codigo = solicitud.codigo.replace("SOL-", f"{new_prefix}-")
        
        # Update references in attachments before changing the primary record
        db.query(EvdpAdjuntoDB).filter(EvdpAdjuntoDB.codigo_solicitud == solicitud.codigo).update({"codigo_solicitud": new_codigo})
        solicitud.codigo = new_codigo

    solicitud.estado_revision = "Finalizado"
    solicitud.calificacion_ro = payload.calificacion_ro
    solicitud.observaciones_incidente = payload.observaciones_incidente or ""
    solicitud.tipo_evento_n1 = payload.tipo_evento_n1 or ""
    solicitud.tipo_evento_n2 = payload.tipo_evento_n2 or ""
    solicitud.causas = payload.causas or ""
    solicitud.linea_negocio_n1 = payload.linea_negocio_n1 or ""
    solicitud.linea_negocio_n2 = payload.linea_negocio_n2 or ""
    solicitud.macroproceso = payload.macroproceso or ""
    solicitud.proceso = payload.proceso or ""
    solicitud.dueno_proceso = payload.dueno_proceso or ""
    solicitud.tipo_perdida = payload.tipo_perdida or ""
    solicitud.monto_final_validado = payload.monto_final_validado or ""
    solicitud.estado_final = payload.estado_final or ""
    solicitud.asociacion_riesgo_maf = payload.asociacion_riesgo_maf or ""
    solicitud.plan_accion = payload.plan_accion or ""
    solicitud.plan_descripcion = payload.plan_descripcion or ""
    solicitud.plan_responsable = payload.plan_responsable or ""
    solicitud.plan_area = payload.plan_area or ""
    solicitud.plan_unidad = payload.plan_unidad or ""
    solicitud.plan_fecha_implementacion = payload.plan_fecha_implementacion or ""
    solicitud.plan_estado = payload.plan_estado or ""
    
    if payload.descripcion_corta:
        solicitud.descripcion_corta = payload.descripcion_corta
    if payload.descripcion:
        solicitud.descripcion = payload.descripcion
        
    solicitud.jefe_nombre = payload.jefe_nombre or ""
    solicitud.jefe_cargo = payload.jefe_cargo or ""
    solicitud.factor_riesgo = payload.factor_riesgo or ""

    solicitud.estado_evento = payload.estado_evento or ""
    # La descripción del recupero solo aplica cuando el evento está "Abierto"
    solicitud.descripcion_recupero = (payload.descripcion_recupero or "") if payload.estado_evento == "Abierto" else ""

    solicitud.codigo_riesgo = (payload.codigo_riesgo or "").upper()
    solicitud.tipo_afectacion_riesgo = payload.tipo_afectacion_riesgo or ""
    solicitud.nivel_exposicion = payload.nivel_exposicion or ""
    
    solicitud.mb_moneda = payload.mb_moneda or ""
    solicitud.mb_simbolo = payload.mb_simbolo or ""
    solicitud.mb_monto = payload.mb_monto or ""
    solicitud.mb_tc = payload.mb_tc or ""
    solicitud.mb_soles = payload.mb_soles or ""
    
    solicitud.mr_moneda = payload.mr_moneda or ""
    solicitud.mr_simbolo = payload.mr_simbolo or ""
    solicitud.mr_monto = payload.mr_monto or ""
    solicitud.mr_tc = payload.mr_tc or ""
    solicitud.mr_soles = payload.mr_soles or ""
    
    solicitud.og_moneda = payload.og_moneda or ""
    solicitud.og_simbolo = payload.og_simbolo or ""
    solicitud.og_monto = payload.og_monto or ""
    solicitud.og_tc = payload.og_tc or ""
    solicitud.og_soles = payload.og_soles or ""
    solicitud.og_detalle = payload.og_detalle or ""
    
    solicitud.neta_soles = payload.neta_soles or ""

    solicitud.analista_ro = user.get("full_name")
    solicitud.fecha_analisis = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    db.commit()
    return {"message": "Análisis RO guardado correctamente", "codigo": solicitud.codigo}


@router.get("/stats/summary", summary="Resumen estadístico")
def get_stats(db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    q = db.query(EvdpSolicitudDB)
    if user.get("role") not in ("admin", "RO", "Administrador RO"):
        q = q.filter(EvdpSolicitudDB.usuario == user.get("username"))
        
    total = q.count()
    pendientes = q.filter(EvdpSolicitudDB.estado_revision == "Pendiente").count()
    cerrados = q.filter(EvdpSolicitudDB.estado_final == "Cerrado").count()
    en_analisis = total - pendientes - cerrados
    
    return {
        "total": total, 
        "pendientes": pendientes, 
        "cerrados": cerrados, 
        "en_analisis": max(0, en_analisis)
    }
