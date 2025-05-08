from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from backend.app.db.database import SessionLocal
from backend.app.db.models import LeagueMetrics, Leagues, Teams
from backend.app.schemas.leagues import LeaguesBase
from backend.app.schemas.auxiliary_metrics import LeagueMetricsBase
from backend.app.schemas.teams import TeamsBase

router = APIRouter()

# ───── Dependency ─────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ───── Endpoints ─────

@router.get(
    "/",
    response_model=List[LeaguesBase],
    summary="Get All Leagues",
    description="Devuelve todas las ligas disponibles en el sistema."
)
def get_all_leagues(db: Session = Depends(get_db)):
    return db.query(Leagues).all()

@router.get(
    "/{league_id}",
    response_model=LeaguesBase,
    summary="Get League By ID",
    description="Devuelve la información de una liga específica por su ID."
)
def get_league_by_id(league_id: int, db: Session = Depends(get_db)):
    league = db.query(Leagues).filter(Leagues.league_id == league_id).first()
    if not league:
        raise HTTPException(status_code=404, detail="League not found.")
    return league

# ───── Equipos por liga ─────
@router.get(
    "/{league_id}/teams",
    response_model=List[TeamsBase],
    summary="Get Teams By League",
    description="Devuelve todos los equipos que pertenecen a una liga específica, ordenados alfabéticamente."
)
def get_teams_by_league(league_id: int, db: Session = Depends(get_db)):
    teams = db.query(Teams).filter(Teams.league_id == league_id).order_by(Teams.name).all()
    if not teams:
        raise HTTPException(status_code=404, detail="No teams found for this league.")
    return teams

# ───── Métricas por liga ─────
@router.get(
    "/{league_id}/metrics",
    response_model=List[LeagueMetricsBase],
    summary="Get League Metrics",
    description="Devuelve todas las métricas agregadas calculadas para una liga específica."
)
def get_metrics_by_league(league_id: int, db: Session = Depends(get_db)):
    metrics = db.query(LeagueMetrics).filter(LeagueMetrics.league_id == league_id).all()
    if not metrics:
        raise HTTPException(status_code=404, detail="No metrics found for this league.")
    return metrics