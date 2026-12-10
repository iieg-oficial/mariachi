from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.api.routes.mapalab_mcp_internal import _require_internal_token
from app.models.asistente_consulta import AsistenteConsulta
from app.schemas.asistente import AsistenteConsultaBatch, AsistenteValoracionBatch

router = APIRouter(prefix="/internal/mapalab/asistente", tags=["mapalab internal"])


@router.post("/consultas")
async def registrar_consultas(
    payload: AsistenteConsultaBatch,
    db: Session = Depends(get_db),
    _: None = Depends(_require_internal_token),
):
    ids = [item.id_consulta for item in payload.items]
    existentes = {fila[0] for fila in db.query(AsistenteConsulta.id_consulta).filter(AsistenteConsulta.id_consulta.in_(ids)).all()} if ids else set()
    inserts = 0
    for item in payload.items:
        if item.id_consulta in existentes:
            continue
        existentes.add(item.id_consulta)
        datos = item.model_dump()
        timestamp = datos.pop("timestamp").replace(tzinfo=None)
        db.add(AsistenteConsulta(**datos, timestamp=timestamp, dia=timestamp.date()))
        inserts += 1
    db.commit()
    return {"ok": True, "inserts": inserts}


@router.post("/valoraciones")
async def registrar_valoraciones(
    payload: AsistenteValoracionBatch,
    db: Session = Depends(get_db),
    _: None = Depends(_require_internal_token),
):
    actualizadas = 0
    for item in sorted(payload.items, key=lambda v: v.timestamp):
        consulta = db.get(AsistenteConsulta, item.id_consulta)
        if consulta is None:
            continue
        consulta.valoracion = item.valor
        consulta.valorada_at = item.timestamp.replace(tzinfo=None)
        actualizadas += 1
    db.commit()
    return {"ok": True, "actualizadas": actualizadas}
