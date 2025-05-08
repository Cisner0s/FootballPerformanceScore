from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.db.database import SessionLocal
from backend.app.db.models import GoalkeeperStats
from backend.app.schemas.goalkeeper_stats import GoalkeeperStatsBase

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
    response_model=GoalkeeperStatsBase,
    summary="Get Goalkeeper Stats By Match",
    description="Devuelve las estadísticas completas de un portero en un partido específico."
)
def get_goalkeeper_stats(player_id: int, match_id: int, db: Session = Depends(get_db)):
    stats = db.query(GoalkeeperStats).filter(
        GoalkeeperStats.player_id == player_id,
        GoalkeeperStats.match_id == match_id
    ).first()
    
    if not stats:
        raise HTTPException(status_code=404, detail="Goalkeeper stats not found.")
    
    return stats
