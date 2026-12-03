import re

from pydantic import BaseModel, field_validator

HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


class PaletaIn(BaseModel):
    name: str
    tipo: str
    severidad: str | None = None
    n_classes: int | None = None
    colors: list[str]

    @field_validator("name", "tipo")
    @classmethod
    def _no_vacio(cls, valor: str) -> str:
        valor = valor.strip()
        if not valor:
            raise ValueError("No puede estar vacío")
        return valor

    @field_validator("colors")
    @classmethod
    def _colores_validos(cls, valor: list[str]) -> list[str]:
        if len(valor) < 2:
            raise ValueError("La paleta necesita al menos 2 colores")
        if any(not HEX_RE.match(c) for c in valor):
            raise ValueError("Cada color debe tener el formato #RRGGBB")
        return [c.upper() for c in valor]


class PaletaOut(BaseModel):
    id: int | None
    name: str
    tipo: str
    severidad: str
    n_classes: int | None
    colors: list[str]
