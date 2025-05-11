# backend/app/api/players.py
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy import Float, and_, func, or_
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy import func, union_all
from backend.app.db.models import FieldPlayerRatings, GoalkeeperRatings, Players
from backend.app.db.database import SessionLocal
from backend.app.db.models import FieldPlayerRatings, PlayerPositionsInMatch, Players, Positions
from backend.app.schemas.players import PlayersBase
from backend.app.schemas.positions import PositionsBase
from backend.app.schemas.positionsInMatch import PlayerPositionsInMatchBase
from sqlalchemy.orm import aliased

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
    summary="Search Players By Name and Optional Role",
    description="Permite buscar jugadores por nombre o apellido, opcionalmente filtrando por role_id (campo o portero)."
)
def search_players_by_name(
    name: str,
    role_id: int = Query(None),
    db: Session = Depends(get_db)
):
    # Buscar jugadores por nombre o apellido
    base_query = (
        db.query(Players)
        .filter(
                or_(
                    Players.first_name.ilike(f"%{name}%"),
                    Players.last_name.ilike(f"%{name}%"),
                    func.concat(Players.first_name, ' ', Players.last_name).ilike(f"%{name}%"),
                    func.concat(Players.last_name, ' ', Players.first_name).ilike(f"%{name}%")
                )
            )
    )

    players = base_query.all()

    if role_id is None:
        return players

    # Filtrar por role_id si se especifica
    field_ids = db.query(FieldPlayerRatings.player_id).filter(FieldPlayerRatings.role_id == role_id)
    gk_ids = db.query(GoalkeeperRatings.player_id).filter(GoalkeeperRatings.role_id == role_id)

    # IDs únicos
    valid_ids = {pid for (pid,) in field_ids.union(gk_ids).all()}

    # Retornar solo jugadores que tengan ese role_id asociado
    filtered = [player for player in players if player.player_id in valid_ids]

    return filtered

@router.get(
    "/filter",
    response_model=List[PlayersBase],
    summary="Filter Players",
    description="Devuelve jugadores filtrados por posición, roles, nacionalidad, nacimiento, liga, equipo y rating."
)
def filter_players(
    position_id: int = Query(None),
    roles: List[int] = Query(None),
    nationality: str = Query(None),
    birth_from: str = Query(None),
    birth_to: str = Query(None),
    league_id: int = Query(None),
    team_id: int = Query(None),
    min_rating: float = Query(4.0),
    max_rating: float = Query(9.9),
    db: Session = Depends(get_db)
):
    query = db.query(Players)

    if position_id:
        from backend.app.db.models import PlayerPositionsInMatch
        query = query.join(PlayerPositionsInMatch).filter(PlayerPositionsInMatch.position_id == position_id)

    if roles:
        from backend.app.db.models import FieldPlayerRatings, GoalkeeperRatings
        field = db.query(FieldPlayerRatings.player_id).filter(FieldPlayerRatings.role_id.in_(roles))
        gk = db.query(GoalkeeperRatings.player_id).filter(GoalkeeperRatings.role_id.in_(roles))
        valid_ids = {id for (id,) in field.union(gk).all()}
        query = query.filter(Players.player_id.in_(valid_ids))

    if nationality:
        query = query.filter(Players.nationality == nationality)

    if birth_from:
        query = query.filter(Players.birth_date >= birth_from)
    if birth_to:
        query = query.filter(Players.birth_date <= birth_to)

    if league_id:
        from backend.app.db.models import Teams
        teams_in_league = db.query(Teams.team_id).filter(Teams.league_id == league_id).subquery()
        query = query.filter(Players.team_id.in_(teams_in_league))

    if team_id:
        query = query.filter(Players.team_id == team_id)

    from backend.app.db.models import FieldPlayerRatings, GoalkeeperRatings
    field_r = db.query(FieldPlayerRatings.player_id).filter(FieldPlayerRatings.rating.cast(Float).between(min_rating, max_rating))
    gk_r = db.query(GoalkeeperRatings.player_id).filter(GoalkeeperRatings.rating.cast(Float).between(min_rating, max_rating))
    rating_ids = {id for (id,) in field_r.union(gk_r).all()}
    query = query.filter(Players.player_id.in_(rating_ids))

    return query.all()


@router.get(
    "/featured",
    response_model=List[PlayersBase],
    summary="Get Featured Players (optional by role)",
    description="Devuelve los 12 jugadores con mejor media de rating, opcionalmente filtrado por role_id."
)
def get_featured_players(role_id: int = Query(None), db: Session = Depends(get_db)):
    # Jugadores de campo
    field_query = db.query(
        FieldPlayerRatings.player_id.label("player_id"),
        FieldPlayerRatings.rating.cast(Float).label("rating")
    ).filter(FieldPlayerRatings.rating.isnot(None))

    if role_id:
        field_query = field_query.filter(FieldPlayerRatings.role_id == role_id)

    # Porteros
    gk_query = db.query(
        GoalkeeperRatings.player_id.label("player_id"),
        GoalkeeperRatings.rating.cast(Float).label("rating")
    ).filter(GoalkeeperRatings.rating.isnot(None))

    if role_id:
        gk_query = gk_query.filter(GoalkeeperRatings.role_id == role_id)

    # Unión y agregación
    union = union_all(field_query, gk_query).subquery()

    avg_ratings = (
        db.query(
            union.c.player_id,
            func.avg(union.c.rating).label("avg_rating")
        )
        .group_by(union.c.player_id)
        .order_by(func.avg(union.c.rating).desc())
        .subquery()
    )

    players = (
        db.query(Players)
        .join(avg_ratings, Players.player_id == avg_ratings.c.player_id)
        .all()
    )

    return players

@router.get("/nationalities", summary="Get Unique Nationalities")
def get_unique_nationalities(db: Session = Depends(get_db)):
    result = db.query(Players.nationality).distinct().filter(Players.nationality.isnot(None)).all()
    return [n[0] for n in result]



@router.get("/birth_range", summary="Get Birth Date Range")
def get_birth_date_range(db: Session = Depends(get_db)):
    try:
        # Excluir fechas inválidas explícitamente en la query
        valid_dates = db.query(Players.birth_date).filter(
            and_(
                Players.birth_date.isnot(None),
                Players.birth_date > "1900-01-01"
            )
        )

        min_date = db.query(func.min(Players.birth_date)).filter(Players.birth_date > "1900-01-01").scalar()
        max_date = db.query(func.max(Players.birth_date)).filter(Players.birth_date > "1900-01-01").scalar()

        return {
            "min": min_date.isoformat() if min_date else "",
            "max": max_date.isoformat() if max_date else ""
        }

    except Exception as e:
        print(f"Error in /players/birth_range: {e}")
        raise HTTPException(status_code=500, detail="Error computing birth date range.")


@router.get(
    "/{player_id}/positions",
    response_model=List[PositionsBase],
    summary="Get All Positions Played By Player",
    description="Devuelve todas las posiciones que ha jugado un jugador a lo largo de sus partidos."
)
def get_all_positions_for_player(player_id: int, db: Session = Depends(get_db)):
    positions = (
        db.query(Positions)
        .join(PlayerPositionsInMatch, PlayerPositionsInMatch.position_id == Positions.position_id)
        .filter(PlayerPositionsInMatch.player_id == player_id)
        .distinct()
        .all()
    )
    return positions

@router.get(
    "/{player_id}/positions_in_match",
    response_model=List[PlayerPositionsInMatchBase],
    summary="Get Position Assignments by Match",
    description="Devuelve la lista completa de posiciones jugadas por un jugador, incluyendo nombre y detalles."
)
def get_positions_in_match_for_player(player_id: int, db: Session = Depends(get_db)):
    return (
        db.query(PlayerPositionsInMatch)
        .join(Positions, PlayerPositionsInMatch.position_id == Positions.position_id)
        .filter(PlayerPositionsInMatch.player_id == player_id)
        .all()
    )

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import Float, func, cast
from backend.app.db.models import (
    FieldPlayerRatings, GoalkeeperRatings, Matches, Teams, Players
)
from backend.app.db.database import SessionLocal


@router.get(
    "/{player_id}/matches_summary",
    summary="Get Player Match Summary (with team names, images, score, date and average rating)",
    description="Devuelve los partidos jugados por un jugador, con equipos, marcador, fecha y media de valoración."
)
def get_player_match_summaries(player_id: int, db: Session = Depends(get_db)):
    home = aliased(Teams)
    away = aliased(Teams)

    # Subconsulta: todas las valoraciones del jugador por partido
    field_query = (
        db.query(
            FieldPlayerRatings.match_id.label("match_id"),
            cast(FieldPlayerRatings.rating, Float).label("rating")
        )
        .filter(FieldPlayerRatings.player_id == player_id)
    )

    gk_query = (
        db.query(
            GoalkeeperRatings.match_id.label("match_id"),
            cast(GoalkeeperRatings.rating, Float).label("rating")
        )
        .filter(GoalkeeperRatings.player_id == player_id)
    )

    all_ratings = union_all(field_query, gk_query).subquery()

    avg_ratings = (
        db.query(
            all_ratings.c.match_id,
            func.avg(all_ratings.c.rating).label("rating")
        )
        .group_by(all_ratings.c.match_id)
        .subquery()
    )

    matches = (
        db.query(
            Matches.match_id,
            Matches.match_date,
            Matches.home_score,
            Matches.away_score,
            home.name.label("home_team_name"),
            home.image_path.label("home_team_image"),
            away.name.label("away_team_name"),
            away.image_path.label("away_team_image"),
            avg_ratings.c.rating
        )
        .join(avg_ratings, avg_ratings.c.match_id == Matches.match_id)
        .join(home, Matches.home_team_id == home.team_id)
        .join(away, Matches.away_team_id == away.team_id)
        .order_by(Matches.match_date.asc())
        .all()
    )

    return [dict(row._mapping) for row in matches]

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
