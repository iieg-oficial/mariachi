"""paletas de simbologia editables

Revision ID: pal3t4s0001
Revises: mu3rt0s0001
Create Date: 2026-12-03 10:00:00.000000
"""
import sqlalchemy as sa

from alembic import op
from app.core.time import utcnow
from app.services.palette_service import leer_csv

revision = "pal3t4s0001"
down_revision = "mu3rt0s0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "paletas" not in inspector.get_table_names():
        op.create_table(
            "paletas",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("nombre", sa.String(), nullable=False, unique=True),
            sa.Column("tipo", sa.String(), nullable=False),
            sa.Column("severidad", sa.String(), nullable=True),
            sa.Column("n_classes", sa.Integer(), nullable=True),
            sa.Column("colores", sa.JSON(), nullable=False),
            sa.Column("creado_en", sa.DateTime(), nullable=True),
            sa.Column("actualizado_en", sa.DateTime(), nullable=True),
        )
        op.create_index("ix_paletas_id", "paletas", ["id"])
    tabla = sa.table(
        "paletas",
        sa.column("nombre", sa.String),
        sa.column("tipo", sa.String),
        sa.column("severidad", sa.String),
        sa.column("n_classes", sa.Integer),
        sa.column("colores", sa.JSON),
        sa.column("creado_en", sa.DateTime),
        sa.column("actualizado_en", sa.DateTime),
    )
    existentes = {fila[0] for fila in bind.execute(sa.select(tabla.c.nombre))}
    ahora = utcnow()
    nuevas = [
        {
            "nombre": p["name"],
            "tipo": p["tipo"],
            "severidad": p["severidad"] or None,
            "n_classes": p["n_classes"],
            "colores": p["colors"],
            "creado_en": ahora,
            "actualizado_en": ahora,
        }
        for p in leer_csv()
        if p["name"] not in existentes
    ]
    if nuevas:
        op.bulk_insert(tabla, nuevas)


def downgrade() -> None:
    op.drop_index("ix_paletas_id", table_name="paletas")
    op.drop_table("paletas")
