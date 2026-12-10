from sqlalchemy import Boolean, Column, Date, DateTime, Index, Integer, SmallInteger, String, Text
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base


class AsistenteConsulta(Base):
    __tablename__ = "asistente_consultas"
    __table_args__ = (
        Index("ix_asistente_consultas_ts", "timestamp"),
        Index("ix_asistente_consultas_dia", "dia"),
        {"schema": "huachicol"},
    )

    id_consulta = Column(String(16), primary_key=True)
    timestamp = Column(DateTime, nullable=False)
    dia = Column(Date, nullable=False)
    pregunta = Column(Text, nullable=False)
    historial_mensajes = Column(Integer, nullable=False, default=0)
    tools = Column(JSONB, nullable=False, default=list)
    vueltas = Column(Integer, nullable=False, default=0)
    fallas_guardia = Column(JSONB, nullable=False, default=list)
    reintentado = Column(Boolean, nullable=False, default=False)
    hubo_mapa = Column(Boolean, nullable=False, default=False)
    resultado = Column(String(20), nullable=False)
    latencia_ms = Column(Integer, nullable=False)
    prompt_tokens = Column(Integer, nullable=False, default=0)
    eval_tokens = Column(Integer, nullable=False, default=0)
    done_length = Column(Boolean, nullable=False, default=False)
    modelo = Column(String(80), nullable=True)
    digest = Column(String(12), nullable=True)
    instrucciones = Column(String(12), nullable=True)
    ip_hash = Column(String(64), nullable=True)
    trazas = Column(JSONB, nullable=False, default=list)
    metricas_vueltas = Column(JSONB, nullable=False, default=list)
    valoracion = Column(SmallInteger, nullable=True)
    valorada_at = Column(DateTime, nullable=True)
