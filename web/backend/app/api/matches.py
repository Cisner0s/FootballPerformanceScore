from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from backend.app.db.database import SessionLocal
from backend.app.db.models import Matches, Teams, MatchMetrics
from backend.app.schemas.matches import MatchesBase
from backend.app.schemas.auxiliary_metrics import MatchMetricsBase

router = APIRouter()

# ───── Dependency ─────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ───── Todos los partidos ─────
@router.get(
    "/",
    response_model=List[MatchesBase],
    summary="Get All Matches",
    description="Devuelve todos los partidos registrados en el sistema."
)
def get_all_matches(db: Session = Depends(get_db)):
    return db.query(Matches).order_by(Matches.match_date.desc()).all()

# ───── Partido por ID ─────
@router.get(
    "/{match_id}",
    response_model=MatchesBase,
    summary="Get Match By ID",
    description="Devuelve la información completa de un partido específico."
)
def get_match_by_id(match_id: int, db: Session = Depends(get_db)):
    match = db.query(Matches).filter(Matches.match_id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found.")
    return match

# ───── Buscar por código de partido ─────
@router.get(
    "/search/by_code/{match_code}",
    response_model=MatchesBase,
    summary="Search Match By Code",
    description="Busca un partido por su código único (ej: FCB-RMA-2024)."
)
def get_match_by_code(match_code: str, db: Session = Depends(get_db)):
    match = db.query(Matches).filter(Matches.match_code == match_code).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found with that code.")
    return match

# ───── Partidos por equipo ─────
@router.get(
    "/by_team/{team_id}",
    response_model=List[MatchesBase],
    summary="Get Matches By Team",
    description="Devuelve todos los partidos jugados por un equipo, ya sea como local o visitante."
)
def get_matches_by_team(team_id: int, db: Session = Depends(get_db)):
    matches = db.query(Matches).filter(
        (Matches.home_team_id == team_id) | (Matches.away_team_id == team_id)
    ).order_by(Matches.match_date.desc()).all()

    if not matches:
        raise HTTPException(status_code=404, detail="No matches found for this team.")
    return matches

# ───── Partidos por liga ─────
@router.get(
    "/by_league/{league_id}",
    response_model=List[MatchesBase],
    summary="Get Matches By League",
    description="Devuelve todos los partidos en los que al menos uno de los equipos pertenece a la liga indicada."
)
def get_matches_by_league(league_id: int, db: Session = Depends(get_db)):
    matches = db.query(Matches).join(Teams, (Matches.home_team_id == Teams.team_id)).filter(
        Teams.league_id == league_id
    ).union(
        db.query(Matches).join(Teams, (Matches.away_team_id == Teams.team_id)).filter(
            Teams.league_id == league_id
        )
    ).order_by(Matches.match_date.desc()).all()

    if not matches:
        raise HTTPException(status_code=404, detail="No matches found for this league.")
    return matches

# ───── Métricas de partido ─────
@router.get(
    "/{match_id}/metrics",
    response_model=List[MatchMetricsBase],
    summary="Get Match Metrics",
    description="Devuelve las métricas agregadas calculadas para un partido específico."
)
def get_metrics_by_match(match_id: int, db: Session = Depends(get_db)):
    metrics = db.query(MatchMetrics).filter(MatchMetrics.match_id == match_id).all()
    if not metrics:
        raise HTTPException(status_code=404, detail="No metrics found for this match.")
    return metrics
