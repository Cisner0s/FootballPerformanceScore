from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from backend.app.db.database import SessionLocal
from backend.app.db.models import Positions
from backend.app.schemas.positions import PositionsBase

router = APIRouter()

# ───── Dependency ─────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ───── Todas las posiciones ─────
@router.get(
    "/",
    response_model=List[PositionsBase],
    summary="Get All Positions",
    description="Devuelve todas las posiciones disponibles en el sistema, con sus nombres, abreviaturas y descripciones en varios idiomas."
)
def get_all_positions(db: Session = Depends(get_db)):
    return db.query(Positions).order_by(Positions.name).all()

# ───── Posición por ID ─────
@router.get(
    "/{position_id}",
    response_model=PositionsBase,
    summary="Get Position By ID",
    description="Devuelve la información detallada de una posición específica por su ID."
)
def get_position_by_id(position_id: int, db: Session = Depends(get_db)):
    position = db.query(Positions).filter(Positions.position_id == position_id).first()
    if not position:
        raise HTTPException(status_code=404, detail="Position not found.")
    return position
