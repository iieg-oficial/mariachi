from __future__ import annotations

import csv
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.borrador import Borrador
from app.models.paleta import Paleta

PALETTES_CSV = Path(__file__).resolve().parents[1] / "data" / "paletas_simbologia.csv"


def leer_csv() -> list[dict]:
    if not PALETTES_CSV.exists():
        return []

    grouped: dict[str, dict] = {}
    with PALETTES_CSV.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = (row.get("palette_name") or "").strip()
            if not name:
                continue
            tipo = (row.get("tipo_paleta") or "").strip()
            severidad = (row.get("severidad") or "").strip()
            n_classes = (row.get("n_classes") or "").strip()
            try:
                step = int(row.get("step") or 0)
            except (TypeError, ValueError):
                step = 0
            hex_color = (row.get("hex") or "").strip().lstrip("#")
            color = f"#{hex_color.zfill(6).upper()}" if hex_color else ""

            entry = grouped.setdefault(
                name,
                {
                    "name": name,
                    "tipo": tipo,
                    "severidad": severidad,
                    "n_classes": int(n_classes) if n_classes.isdigit() else None,
                    "colors": [],
                    "_steps": [],
                },
            )
            entry["_steps"].append((step, color))

    out: list[dict] = []
    for entry in grouped.values():
        entry["_steps"].sort(key=lambda t: t[0])
        entry["colors"] = [c for _, c in entry["_steps"]]
        del entry["_steps"]
        out.append(entry)

    out.sort(key=lambda e: (e["tipo"], e["name"]))
    return out


def paleta_a_dict(paleta: Paleta) -> dict:
    return {
        "id": paleta.id,
        "name": paleta.nombre,
        "tipo": paleta.tipo,
        "severidad": paleta.severidad or "",
        "n_classes": paleta.n_classes,
        "colors": list(paleta.colores),
    }


def load_palettes(db: Session) -> list[dict]:
    paletas = db.query(Paleta).order_by(Paleta.tipo, Paleta.nombre).all()
    if not paletas:
        return [{"id": None, **p} for p in leer_csv()]
    return [paleta_a_dict(p) for p in paletas]


def _normalizar(colores: list) -> list[str]:
    return [str(c).upper() for c in colores]


def _coincide_por_colores(usados: list[str], colores: list[str]) -> bool:
    if not usados or len(usados) > len(colores):
        return False
    recorte = colores[: len(usados)]
    return usados == recorte or usados == recorte[::-1]


def usos_de_paletas(db: Session, paletas: list[dict]) -> dict[str, list[dict]]:
    ultimos: dict[str, dict] = {}
    filas = (
        db.query(Borrador.resource_id, Borrador.data)
        .filter(Borrador.resource_type == "sld")
        .order_by(Borrador.id)
        .all()
    )
    for resource_id, data in filas:
        ultimos[resource_id] = data or {}

    usos: dict[str, list[dict]] = {}
    for resource_id, data in ultimos.items():
        nombre_tabla = (data.get("tabla") or {}).get("paleta")
        usados = _normalizar(data.get("colors") or [])
        capa = data.get("style_title") or data.get("layer_name") or resource_id.split(":")[-1]
        for paleta in paletas:
            if nombre_tabla == paleta["name"] or _coincide_por_colores(usados, _normalizar(paleta["colors"])):
                usos.setdefault(paleta["name"], []).append({"resource_id": resource_id, "capa": capa})
    return usos
