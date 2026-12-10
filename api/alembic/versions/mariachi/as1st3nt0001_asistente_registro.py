"""registro del asistente de mapalab e id de consulta en mcp_events

Revision ID: as1st3nt0001
Revises: pal3t4s0001
Create Date: 2026-12-10 16:00:00.000000
"""
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision = "as1st3nt0001"
down_revision = "pal3t4s0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("mcp_events", sa.Column("id_consulta", sa.String(length=16), nullable=True), schema="huachicol")
    op.create_index("ix_mcp_events_id_consulta", "mcp_events", ["id_consulta"], schema="huachicol")
    op.create_table(
        "asistente_consultas",
        sa.Column("id_consulta", sa.String(length=16), primary_key=True),
        sa.Column("timestamp", sa.DateTime(), nullable=False),
        sa.Column("dia", sa.Date(), nullable=False),
        sa.Column("pregunta", sa.Text(), nullable=False),
        sa.Column("historial_mensajes", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("tools", JSONB(), nullable=False, server_default="[]"),
        sa.Column("vueltas", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("fallas_guardia", JSONB(), nullable=False, server_default="[]"),
        sa.Column("reintentado", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("hubo_mapa", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("resultado", sa.String(length=20), nullable=False),
        sa.Column("latencia_ms", sa.Integer(), nullable=False),
        sa.Column("prompt_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("eval_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("done_length", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("modelo", sa.String(length=80), nullable=True),
        sa.Column("digest", sa.String(length=12), nullable=True),
        sa.Column("instrucciones", sa.String(length=12), nullable=True),
        sa.Column("ip_hash", sa.String(length=64), nullable=True),
        sa.Column("trazas", JSONB(), nullable=False, server_default="[]"),
        sa.Column("metricas_vueltas", JSONB(), nullable=False, server_default="[]"),
        sa.Column("valoracion", sa.SmallInteger(), nullable=True),
        sa.Column("valorada_at", sa.DateTime(), nullable=True),
        schema="huachicol",
    )
    op.create_index("ix_asistente_consultas_ts", "asistente_consultas", ["timestamp"], schema="huachicol")
    op.create_index("ix_asistente_consultas_dia", "asistente_consultas", ["dia"], schema="huachicol")


def downgrade() -> None:
    op.drop_index("ix_asistente_consultas_dia", table_name="asistente_consultas", schema="huachicol")
    op.drop_index("ix_asistente_consultas_ts", table_name="asistente_consultas", schema="huachicol")
    op.drop_table("asistente_consultas", schema="huachicol")
    op.drop_index("ix_mcp_events_id_consulta", table_name="mcp_events", schema="huachicol")
    op.drop_column("mcp_events", "id_consulta", schema="huachicol")
