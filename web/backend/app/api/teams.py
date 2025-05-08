from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from backend.app.db.database import SessionLocal
from backend.app.db.models import Matches, Teams, Players, TeamMetrics
from backend.app.schemas.teams import TeamsBase
from backend.app.schemas.players import PlayersBase
from backend.app.schemas.auxiliary_metrics import TeamMetricsBase
from backend.app.schemas.matches import MatchesBase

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
    response_model=List[TeamsBase],
    summary="Get All Teams",
    description="Devuelve todos los equipos registrados en el sistema."
)
def get_all_teams(db: Session = Depends(get_db)):
    return db.query(Teams).all()

@router.get(
    "/{team_id}",
    response_model=TeamsBase,
    summary="Get Team By ID",
    description="Devuelve la información básica de un equipo a partir de su ID."
)
def get_team_by_id(team_id: int, db: Session = Depends(get_db)):
    team = db.query(Teams).filter(Teams.team_id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found.")
    return team

@router.get(
    "/{team_id}/players",
    response_model=List[PlayersBase],
    summary="Get Players By Team",
    description="Devuelve todos los jugadores que pertenecen al equipo especificado."
)
def get_players_by_team(team_id: int, db: Session = Depends(get_db)):
    players = db.query(Players).filter(Players.team_id == team_id).all()
    if not players:
        raise HTTPException(status_code=404, detail="No players found for this team.")
    return players

@router.get(
    "/{team_id}/metrics",
    response_model=List[TeamMetricsBase],
    summary="Get Team Metrics",
    description="Devuelve las métricas agregadas asociadas a un equipo específico."
)
def get_metrics_by_team(team_id: int, db: Session = Depends(get_db)):
    metrics = db.query(TeamMetrics).filter(TeamMetrics.team_id == team_id).all()
    if not metrics:
        raise HTTPException(status_code=404, detail="No metrics found for this team.")
    return metrics

@router.get(
    "/{team_id}/matches",
    response_model=List[MatchesBase],
    summary="Get Matches Played By Team",
    description="Devuelve todos los partidos en los que el equipo ha participado, ya sea como local o como visitante."
)
def get_matches_by_team(team_id: int, db: Session = Depends(get_db)):
    matches = db.query(Matches).filter(
        (Matches.home_team_id == team_id) | (Matches.away_team_id == team_id)
    ).order_by(Matches.match_date.desc()).all()

    if not matches:
        raise HTTPException(status_code=404, detail="No matches found for this team.")

    return matches