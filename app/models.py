from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.sql import func
from .database import Base

class UsuarioDB(Base):
    __tablename__ = "RO_USUARIOS"

    id_usuario = Column("ID_Usuario", Integer, primary_key=True, index=True, autoincrement=True)
    correo = Column("Correo", String(150), unique=True, index=True, nullable=False)
    nombre_completo = Column("Nombre_Completo", String(200), nullable=False)
    cargo = Column("Cargo", String(100), nullable=True)
    area = Column("Area", String(100), nullable=True)
    
    password_hash = Column("Password_Hash", String(255), nullable=False)
    rol = Column("Rol", String(50), nullable=False, default="Usuario")
    requiere_cambio_clave = Column("Requiere_Cambio_Clave", Boolean, nullable=False, default=True)
    activo = Column("Activo", Boolean, nullable=False, default=True)
    
    fecha_creacion = Column("Fecha_Creacion", DateTime, default=func.now())
    fecha_actualizacion = Column("Fecha_Actualizacion", DateTime, default=func.now(), onupdate=func.now())

class EvdpSolicitudDB(Base):
    __tablename__ = "RO_EVDP_SOLICITUDES"

    id_solicitud = Column("ID_Solicitud", Integer, primary_key=True, index=True, autoincrement=True)
    codigo = Column("Codigo", String(50), unique=True, index=True, nullable=False)
    fecha_registro = Column("Fecha_Registro", DateTime, default=func.now())
    usuario = Column("Usuario", String(150))
    nombre_completo = Column("Nombre_Completo", String(200))
    
    # Sección 1
    fecha_ocurrencia = Column("Fecha_Ocurrencia", String(20))
    fecha_deteccion = Column("Fecha_Deteccion", String(20))
    area_unidad = Column("Area_Unidad", String(100))
    unidad = Column("Unidad", String(100))
    macroproceso_afectado = Column("Macroproceso_Afectado", String(255))
    proceso_afectado = Column("Proceso_Afectado", String(255))
    lugar = Column("Lugar", String(200))
    
    # Sección 2
    descripcion_corta = Column("Descripcion_Corta", String(255))
    descripcion = Column("Descripcion", String(None)) # Text
    tipo_afectacion = Column("Tipo_Afectacion", String(255))
    
    # Sección 3
    impacto_economico = Column("Impacto_Economico", String(30))
    monto_estimado = Column("Monto_Estimado", String(500))
    tipo_impacto = Column("Tipo_Impacto", String(100))
    
    # Sección 4
    estado_actual = Column("Estado_Actual", String(100))
    
    # Sección 5
    contacto = Column("Contacto", String(200))
    adjuntos_nota = Column("Adjuntos_Nota", String(500))
    # 'archivos' ya no va como campo porque está en tabla secundaria, pero la dejamos para legacy logic si se usaba CSV, no, mejor la quitamos o la dejamos nula.
    
    # Análisis RO
    estado_revision = Column("Estado_Revision", String(50), default="Pendiente")
    calificacion_ro = Column("Calificacion_RO", String(50))
    observaciones_incidente = Column("Observaciones_Incidente", String(None))
    tipo_evento_n1 = Column("Tipo_Evento_N1", String(100))
    tipo_evento_n2 = Column("Tipo_Evento_N2", String(100))
    causas = Column("Causas", String(500))
    linea_negocio_n1 = Column("Linea_Negocio_N1", String(100))
    linea_negocio_n2 = Column("Linea_Negocio_N2", String(100))
    macroproceso = Column("Macroproceso", String(255))
    proceso = Column("Proceso", String(255))
    dueno_proceso = Column("Dueno_Proceso", String(255))
    tipo_perdida = Column("Tipo_Perdida", String(100))
    monto_final_validado = Column("Monto_Final_Validado", String(255))
    estado_final = Column("Estado_Final", String(100))
    asociacion_riesgo_maf = Column("Asociacion_Riesgo_MAF", String(100))
    plan_accion = Column("Plan_Accion", String(100))  # Código correlativo del plan de acción (PA-0001, PA-0002, ...)
    plan_descripcion = Column("Plan_Descripcion", Text)
    plan_responsable = Column("Plan_Responsable", String(200))
    plan_area = Column("Plan_Area", String(150))
    plan_unidad = Column("Plan_Unidad", String(150))
    plan_fecha_implementacion = Column("Plan_Fecha_Implementacion", String(20))
    plan_estado = Column("Plan_Estado", String(50))  # Implementado | Pendiente | En Proceso | Vencido

    # Jefatura / Factor de riesgo
    jefe_nombre = Column("Jefe_Nombre", String(200))
    jefe_cargo = Column("Jefe_Cargo", String(200))
    factor_riesgo = Column("Factor_Riesgo", String(200))

    # Proceso de Recuperación
    estado_evento = Column("Estado_Evento", String(50))
    descripcion_recupero = Column("Descripcion_Recupero", Text)

    # Identificación de Riesgos
    codigo_riesgo = Column("Codigo_Riesgo", String(50))
    tipo_afectacion_riesgo = Column("Tipo_Afectacion_Riesgo", String(50))
    nivel_exposicion = Column("Nivel_Exposicion", String(20))
    analista_ro = Column("Analista_RO", String(150))
    fecha_analisis = Column("Fecha_Analisis", String(20))
    fecha_contable = Column("Fecha_Contable", String(20))
    nombre_cta_contable = Column("Nombre_Cta_Contable", String(255))
    cta_contable = Column("Cta_Contable", String(100))
    
    # Montos y conversiones
    usd_monto_perdida_bruta = Column("USD_Monto_Perdida_Bruta", String(50))
    usd_tipo_cambio_bruta = Column("USD_Tipo_Cambio_Bruta", String(50))
    usd_monto_perdida_bruta_pen = Column("USD_Monto_Perdida_Bruta_PEN", String(50))
    usd_monto_recuperado = Column("USD_Monto_Recuperado", String(50))
    usd_tipo_cambio_recuperado = Column("USD_Tipo_Cambio_Recuperado", String(50))
    usd_monto_recuperado_pen = Column("USD_Monto_Recuperado_PEN", String(50))
    usd_monto_perdida_neta = Column("USD_Monto_Perdida_Neta", String(50))
    usd_monto_perdida_neta_pen = Column("USD_Monto_Perdida_Neta_PEN", String(50))
    pen_monto_perdida_bruta = Column("PEN_Monto_Perdida_Bruta", String(50))
    pen_otros_gastos = Column("PEN_Otros_Gastos", String(50))
    pen_monto_recuperado = Column("PEN_Monto_Recuperado", String(50))
    pen_monto_perdida_neta = Column("PEN_Monto_Perdida_Neta", String(50))

    # Nueva tabla de importes
    mb_moneda = Column("MB_Moneda", String(50))
    mb_simbolo = Column("MB_Simbolo", String(10))
    mb_monto = Column("MB_Monto", String(50))
    mb_tc = Column("MB_TC", String(50))
    mb_soles = Column("MB_Soles", String(50))
    
    mr_moneda = Column("MR_Moneda", String(50))
    mr_simbolo = Column("MR_Simbolo", String(10))
    mr_monto = Column("MR_Monto", String(50))
    mr_tc = Column("MR_TC", String(50))
    mr_soles = Column("MR_Soles", String(50))

    og_moneda = Column("OG_Moneda", String(50))
    og_simbolo = Column("OG_Simbolo", String(10))
    og_monto = Column("OG_Monto", String(50))
    og_tc = Column("OG_TC", String(50))
    og_soles = Column("OG_Soles", String(50))
    og_detalle = Column("OG_Detalle", Text)

    neta_soles = Column("Neta_Soles", String(50))

class EvdpAdjuntoDB(Base):
    __tablename__ = "RO_EVDP_ADJUNTOS"

    id_adjunto = Column("ID_Adjunto", Integer, primary_key=True, index=True, autoincrement=True)
    codigo_solicitud = Column("Codigo_Solicitud", String(50), nullable=False, index=True)
    nombre_archivo = Column("Nombre_Archivo", String(255), nullable=False)
    tipo_mime = Column("Tipo_Mime", String(100), nullable=False)
    contenido_base64 = Column("Contenido_Base64", String(None), nullable=False) # VARCHAR(MAX)
    fecha_subida = Column("Fecha_Subida", DateTime, default=func.now())
