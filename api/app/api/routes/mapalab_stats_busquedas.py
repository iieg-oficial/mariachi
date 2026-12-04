from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.api.routes.mapalab_stats import Period, get_period
from app.models.user import Usuario
from app.schemas.mapalab_event import SearchStatRow

router = APIRouter(prefix="/mapalab-stats", tags=["mapalab stats"])

_SQL_BUSQUEDAS = text(
    """
    SELECT lower(btrim(props->>'query')) AS query,
           COUNT(*) AS searches,
           COUNT(*) FILTER (WHERE props->>'results' = '0') AS empty,
           COUNT(DISTINCT session_id) AS unique_sessions,
           MAX(ts) AS last_seen
    FROM huachicol.events
    WHERE event_name = 'layer_search'
      AND app = :app
      AND ts >= :df AND ts < :dt_siguiente
      AND length(btrim(props->>'query')) >= :min_len
    GROUP BY 1
    HAVING NOT :solo_vacias OR COUNT(*) FILTER (WHERE props->>'results' = '0') > 0
    ORDER BY CASE WHEN :solo_vacias THEN COUNT(*) FILTER (WHERE props->>'results' = '0') END DESC NULLS LAST,
             searches DESC,
             unique_sessions DESC
    LIMIT :limit
    """
)


@router.get("/searches", response_model=list[SearchStatRow], response_model_by_alias=True)
async def top_searches(
    limit: int = Query(default=50, ge=1, le=200),
    solo_vacias: bool = Query(default=False),
    min_len: int = Query(default=3, ge=1, le=20),
    period: Period = Depends(get_period),
    db: Session = Depends(get_db),
    _current: Usuario = Depends(get_current_user),
) -> list[SearchStatRow]:
    rows = db.execute(
        _SQL_BUSQUEDAS,
        {
            **period.range_params,
            "dt_siguiente": period.dt + timedelta(days=1),
            "solo_vacias": solo_vacias,
            "min_len": min_len,
            "limit": limit,
        },
    ).mappings().all()
    return [
        SearchStatRow(
            query=r["query"],
            searches=r["searches"] or 0,
            empty=r["empty"] or 0,
            unique_sessions=r["unique_sessions"] or 0,
            last_seen=r["last_seen"],
        )
        for r in rows
    ]
