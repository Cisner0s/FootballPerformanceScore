# backend/app/api/players.py
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List

from backend.app.db.database import SessionLocal
from backend.app.db.models import PlayerPositionsInMatch, Players, Positions
from backend.app.schemas.players import PlayersBase
from backend.app.schemas.positions import PositionsBase

router = APIRouter()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get(
    "/",
    response_model=List[PlayersBase],
    summary="Get All Players",
    description="Devuelve todos los jugadores disponibles en la base de datos."
)
def get_all_players(db: Session = Depends(get_db)):
    """Return every player in the database."""
    return db.query(Players).all()

@router.get(
    "/by_team/{team_id}",
    response_model=List[PlayersBase],
    summary="Get Players By Team",
    description="Devuelve todos los jugadores que pertenecen al equipo indicado por su ID."
)
def get_players_by_team(team_id: int, db: Session = Depends(get_db)):
    """Return all players that belong to a given team."""
    players = db.query(Players).filter(Players.team_id == team_id).all()
    if not players:
        raise HTTPException(status_code=404, detail="No players found for this team.")
    return players

@router.get(
    "/search",
    response_model=List[PlayersBase],
    summary="Search Players By Name",
    description="Permite buscar jugadores cuyo nombre o apellido contenga una cadena específica, sin distinguir mayúsculas."
)
def search_players_by_name(name: str, db: Session = Depends(get_db)):
    """Search players using a case-insensitive match on first or last name."""
    players = (
        db.query(Players)
        .filter(
            (Players.first_name.ilike(f"%{name}%"))
            | (Players.last_name.ilike(f"%{name}%"))
        )
        .all()
    )
    if not players:
        raise HTTPException(status_code=404, detail="No players match the search.")
    return players

@router.get(
    "/{player_id}",
    response_model=PlayersBase,
    summary="Get Player By ID",
    description="Devuelve la información de un jugador específico, identificado por su ID."
)
def get_player_by_id(player_id: int, db: Session = Depends(get_db)):
    """Return a single player by primary key."""
    player = db.query(Players).filter(Players.player_id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found.")
    return player

@router.get(
    "/{player_id}/match/{match_id}/positions",
    response_model=List[PositionsBase],
    summary="Get Positions Played In Match",
    description="Devuelve una lista de posiciones que el jugador ha ocupado durante un partido concreto, incluyendo el nombre y descripción de cada posición."
)
def get_positions_played_by_player(player_id: int, match_id: int, db: Session = Depends(get_db)):
    positions = (
        db.query(Positions)
        .join(PlayerPositionsInMatch, PlayerPositionsInMatch.position_id == Positions.position_id)
        .filter(
            PlayerPositionsInMatch.player_id == player_id,
            PlayerPositionsInMatch.match_id == match_id
        )
        .all()
    )
    return positions