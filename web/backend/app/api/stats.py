from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.db.database import SessionLocal
from backend.app.db.models import Stats
from backend.app.schemas.stats import (
    StatsBase,
    StatsDefensiveActionsBase,
    StatsPassingBase,
    StatsPassTypesBase,
    StatsPossessionBase,
    StatsMiscellaneousBase,
    StatsSummaryBase
)

router = APIRouter()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get(
    "/{player_id}/match/{match_id}",
    response_model=StatsBase,
    summary="Get Player Stats By Match",
    description="Devuelve las estadísticas generales del jugador en un partido."
)
def get_player_stats(player_id: int, match_id: int, db: Session = Depends(get_db)):
    stats = db.query(Stats).filter(Stats.player_id == player_id, Stats.match_id == match_id).first()
    if not stats:
        raise HTTPException(status_code=404, detail="Stats not found.")
    return stats

@router.get(
    "/{player_id}/match/{match_id}/defensive",
    response_model=StatsDefensiveActionsBase,
    summary="Get Defensive Stats",
    description="Devuelve las estadísticas defensivas del jugador en un partido."
)
def get_defensive_stats(player_id: int, match_id: int, db: Session = Depends(get_db)):
    stats = db.query(Stats).filter(Stats.player_id == player_id, Stats.match_id == match_id).first()
    if not stats or not stats.defensive:
        raise HTTPException(status_code=404, detail="Defensive stats not found.")
    return stats.defensive

@router.get(
    "/{player_id}/match/{match_id}/passing",
    response_model=StatsPassingBase,
    summary="Get Passing Stats",
    description="Devuelve las estadísticas de pases del jugador en un partido."
)
def get_passing_stats(player_id: int, match_id: int, db: Session = Depends(get_db)):
    stats = db.query(Stats).filter(Stats.player_id == player_id, Stats.match_id == match_id).first()
    if not stats or not stats.passing:
        raise HTTPException(status_code=404, detail="Passing stats not found.")
    return stats.passing

@router.get(
    "/{player_id}/match/{match_id}/pass_types",
    response_model=StatsPassTypesBase,
    summary="Get Pass Types Stats",
    description="Devuelve los tipos de pase realizados por el jugador en un partido."
)
def get_pass_types_stats(player_id: int, match_id: int, db: Session = Depends(get_db)):
    stats = db.query(Stats).filter(Stats.player_id == player_id, Stats.match_id == match_id).first()
    if not stats or not stats.pass_types:
        raise HTTPException(status_code=404, detail="Pass types stats not found.")
    return stats.pass_types

@router.get(
    "/{player_id}/match/{match_id}/possession",
    response_model=StatsPossessionBase,
    summary="Get Possession Stats",
    description="Devuelve las estadísticas de posesión y conducción del jugador en un partido."
)
def get_possession_stats(player_id: int, match_id: int, db: Session = Depends(get_db)):
    stats = db.query(Stats).filter(Stats.player_id == player_id, Stats.match_id == match_id).first()
    if not stats or not stats.possession:
        raise HTTPException(status_code=404, detail="Possession stats not found.")
    return stats.possession

@router.get(
    "/{player_id}/match/{match_id}/miscellaneous",
    response_model=StatsMiscellaneousBase,
    summary="Get Miscellaneous Stats",
    description="Devuelve las estadísticas variadas del jugador en un partido."
)
def get_miscellaneous_stats(player_id: int, match_id: int, db: Session = Depends(get_db)):
    stats = db.query(Stats).filter(Stats.player_id == player_id, Stats.match_id == match_id).first()
    if not stats or not stats.miscellaneous:
        raise HTTPException(status_code=404, detail="Miscellaneous stats not found.")
    return stats.miscellaneous

@router.get(
    "/{player_id}/match/{match_id}/summary",
    response_model=StatsSummaryBase,
    summary="Get Summary Stats",
    description="Devuelve las estadísticas resumen del jugador en un partido (goles, xG, acciones clave)."
)
def get_summary_stats(player_id: int, match_id: int, db: Session = Depends(get_db)):
    stats = db.query(Stats).filter(Stats.player_id == player_id, Stats.match_id == match_id).first()
    if not stats or not stats.summary:
        raise HTTPException(status_code=404, detail="Summary stats not found.")
    return stats.summary
