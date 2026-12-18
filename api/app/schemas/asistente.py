from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import Field

from app.schemas._camel import CamelCaseInput

ID_CONSULTA = r"^[0-9a-f]{16}$"


class AsistenteConsultaItem(CamelCaseInput):
    id_consulta: str = Field(..., pattern=ID_CONSULTA)
    timestamp: datetime
    pregunta: str = Field(..., max_length=400)
    historial_mensajes: int = Field(default=0, ge=0, le=20)
    tools: list[dict[str, Any]] = Field(default_factory=list, max_length=40)
    vueltas: int = Field(default=0, ge=0, le=20)
    fallas_guardia: list[str] = Field(default_factory=list, max_length=10)
    reintentado: bool = False
    hubo_mapa: bool = False
    resultado: Literal["ok", "respaldo", "error"]
    latencia_ms: int = Field(..., ge=0)
    prompt_tokens: int = Field(default=0, ge=0)
    eval_tokens: int = Field(default=0, ge=0)
    done_length: bool = False
    modelo: str | None = Field(default=None, max_length=80)
    digest: str | None = Field(default=None, max_length=12)
    instrucciones: str | None = Field(default=None, max_length=12)
    ip_hash: str | None = Field(default=None, max_length=64)
    trazas: list[dict[str, Any]] = Field(default_factory=list, max_length=20)
    metricas_vueltas: list[dict[str, Any]] = Field(default_factory=list, max_length=20)


class AsistenteConsultaBatch(CamelCaseInput):
    items: list[AsistenteConsultaItem] = Field(default_factory=list, max_length=1000)


class AsistenteValoracionItem(CamelCaseInput):
    id_consulta: str = Field(..., pattern=ID_CONSULTA)
    valor: Literal[1, -1]
    timestamp: datetime


class AsistenteValoracionBatch(CamelCaseInput):
    items: list[AsistenteValoracionItem] = Field(default_factory=list, max_length=1000)
