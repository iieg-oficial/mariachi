from sqlalchemy import JSON, Column, DateTime, Integer, String

from app.core.database import Base
from app.core.time import utcnow


class Paleta(Base):
    __tablename__ = "paletas"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False, unique=True)
    tipo = Column(String, nullable=False)
    severidad = Column(String, nullable=True)
    n_classes = Column(Integer, nullable=True)
    colores = Column(JSON, nullable=False)
    creado_en = Column(DateTime, default=utcnow)
    actualizado_en = Column(DateTime, default=utcnow, onupdate=utcnow)
