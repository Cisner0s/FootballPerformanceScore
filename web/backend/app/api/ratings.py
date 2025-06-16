# backend/app/api/ratings.py

from collections import defaultdict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from backend.app.db.database import SessionLocal
from backend.app.db.models import FieldPlayerRatings, GoalkeeperRatings, Matches, Players, PositionRoles, Roles, Teams
from backend.app.schemas.ratings import FieldPlayerRatingsBase, GoalkeeperRatingsBase

router = APIRouter()

# ───────────── Dependency ─────────────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ───────────── Ratings por jugador/rol/partido ─────────────
@router.get(
    "/fieldplayers/{player_id}/match/{match_id}/role/{role_id}",
    response_model=FieldPlayerRatingsBase,
    summary="Get Field Rating By Role",
    description="Devuelve la valoración detallada de un jugador de campo en un partido y rol concretos."
)
def get_field_rating_by_role(player_id: int, match_id: int, role_id: int, db: Session = Depends(get_db)):
    rating = db.query(FieldPlayerRatings).filter(
        FieldPlayerRatings.player_id == player_id,
        FieldPlayerRatings.match_id == match_id,
        FieldPlayerRatings.role_id == role_id
    ).first()
    if not rating:
        raise HTTPException(status_code=404, detail="Rating not found.")
    return rating

@router.get(
    "/goalkeepers/{player_id}/match/{match_id}/role/{role_id}",
    response_model=GoalkeeperRatingsBase,
    summary="Get Goalkeeper Rating By Role",
    description="Devuelve la valoración detallada de un portero en un partido y rol concretos."
)
def get_goalkeeper_rating_by_role(player_id: int, match_id: int, role_id: int, db: Session = Depends(get_db)):
    rating = db.query(GoalkeeperRatings).filter(
        GoalkeeperRatings.player_id == player_id,
        GoalkeeperRatings.match_id == match_id,
        GoalkeeperRatings.role_id == role_id
    ).first()
    if not rating:
        raise HTTPException(status_code=404, detail="Rating not found.")
    return rating

# ───────────── Rankings por rol/posición ─────────────
@router.get(
    "/fieldplayers/role/{role_id}",
    response_model=List[FieldPlayerRatingsBase],
    summary="Get Fieldplayer Rankings By Role",
    description="Devuelve un ranking de valoraciones de jugadores de campo que han sido evaluados bajo un mismo rol."
)
def get_fieldplayer_rankings_by_role(role_id: int, league_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(FieldPlayerRatings).filter(FieldPlayerRatings.role_id == role_id)
    if league_id:
        query = query.join(FieldPlayerRatings.player).filter(FieldPlayerRatings.player.team.has(league_id=league_id))
    return query.order_by(FieldPlayerRatings.rating.desc()).all()

@router.get(
    "/goalkeepers/role/{role_id}",
    response_model=List[GoalkeeperRatingsBase],
    summary="Get Goalkeeper Rankings By Role",
    description="Devuelve un ranking de valoraciones de porteros que han sido evaluados bajo un mismo rol."
)
def get_goalkeeper_rankings_by_role(role_id: int, league_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(GoalkeeperRatings).filter(GoalkeeperRatings.role_id == role_id)
    if league_id:
        query = query.join(GoalkeeperRatings.player).filter(GoalkeeperRatings.player.team.has(league_id=league_id))
    return query.order_by(GoalkeeperRatings.rating.desc()).all()

# ───────────── Distribuciones para gráficas ─────────────
@router.get(
    "/distribution/fieldplayers/role/{role_id}",
    response_model=List[float],
    summary="Get Fieldplayer Rating Distribution By Role",
    description="Devuelve una lista de puntuaciones de jugadores de campo bajo un mismo rol, útil para gráficas de distribución."
)
def get_fieldplayer_rating_distribution_by_role(role_id: int, league_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(FieldPlayerRatings.rating).filter(FieldPlayerRatings.role_id == role_id)
    if league_id:
        query = query.join(FieldPlayerRatings.player).filter(FieldPlayerRatings.player.team.has(league_id=league_id))
    return [float(r[0]) for r in query.all() if r[0] is not None]

@router.get(
    "/distribution/goalkeepers/role/{role_id}",
    response_model=List[float],
    summary="Get Goalkeeper Rating Distribution By Role",
    description="Devuelve una lista de puntuaciones de porteros bajo un mismo rol, útil para gráficas de distribución."
)
def get_goalkeeper_rating_distribution_by_role(role_id: int, league_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(GoalkeeperRatings.rating).filter(GoalkeeperRatings.role_id == role_id)
    if league_id:
        query = query.join(GoalkeeperRatings.player).filter(GoalkeeperRatings.player.team.has(league_id=league_id))
    return [float(r[0]) for r in query.all() if r[0] is not None]


@router.get(
    "/fieldplayers/player/{player_id}/grouped",
    response_model=dict,
    summary="Get Fieldplayer Ratings Grouped By Match",
    description="Devuelve todas las valoraciones de un jugador de campo agrupadas por partido, incluyendo el nombre del rol."
)
def get_fieldplayer_ratings_grouped_by_match(player_id: int, db: Session = Depends(get_db)):
    ratings = (
        db.query(FieldPlayerRatings, Roles.name.label("role_name"))
        .join(Roles, FieldPlayerRatings.role_id == Roles.role_id)
        .filter(FieldPlayerRatings.player_id == player_id)
        .all()
    )

    if not ratings:
        raise HTTPException(status_code=404, detail="No ratings found for this player.")

    grouped = defaultdict(list)
    for rating, role_name in ratings:
        grouped[rating.match_id].append({
            "match_id": rating.match_id,
            "role_id": rating.role_id,
            "role_name": role_name,
            "rating": rating.rating,
            "defensive_performance": rating.defensive_performance,
            "offensive_contribution": rating.offensive_contribution,
            "dribbling_and_carrying": rating.dribbling_and_carrying,
            "playmaking": rating.playmaking,
            "reliability": rating.reliability,
            "discipline": rating.discipline,
            "created_at": rating.created_at
        })

    return grouped

@router.get(
    "/goalkeepers/player/{player_id}/grouped",
    response_model=dict,
    summary="Get Goalkeeper Ratings Grouped By Match",
    description="Devuelve todas las valoraciones de un portero agrupadas por partido, incluyendo el nombre del rol."
)
def get_goalkeeper_ratings_grouped_by_match(player_id: int, db: Session = Depends(get_db)):
    ratings = (
        db.query(GoalkeeperRatings, Roles.name.label("role_name"))
        .join(Roles, GoalkeeperRatings.role_id == Roles.role_id)
        .filter(GoalkeeperRatings.player_id == player_id)
        .all()
    )

    if not ratings:
        raise HTTPException(status_code=404, detail="No ratings found for this goalkeeper.")

    grouped = defaultdict(list)
    for rating, role_name in ratings:
        grouped[rating.match_id].append({
            "match_id": rating.match_id,
            "role_id": rating.role_id,
            "role_name": role_name,
            "rating": rating.rating,
            "basic_performance": rating.basic_performance,
            "out_of_area_actions": rating.out_of_area_actions,
            "footwork": rating.footwork,
            "reliability": rating.reliability,
            "discipline": rating.discipline,
            "offensive_participation": rating.offensive_participation,
            "created_at": rating.created_at
        })

    return grouped

@router.get(
    "/fieldplayers/match/{match_id}/grouped_by_team",
    response_model=dict,
    summary="Get Fieldplayer Ratings By Match Grouped By Team",
    description="Devuelve todas las valoraciones de jugadores de campo en un partido, agrupadas por equipo y jugador, incluyendo el nombre del rol."
)
def get_fieldplayer_ratings_by_match_grouped_by_team(match_id: int, db: Session = Depends(get_db)):
    match = db.query(Matches).filter(Matches.match_id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found.")

    ratings = (
        db.query(FieldPlayerRatings, Roles.name.label("role_name"), Players.team_id)
        .join(Roles, FieldPlayerRatings.role_id == Roles.role_id)
        .join(Players, FieldPlayerRatings.player_id == Players.player_id)
        .filter(FieldPlayerRatings.match_id == match_id)
        .all()
    )

    home_team = db.query(Teams).filter(Teams.team_id == match.home_team_id).first()
    away_team = db.query(Teams).filter(Teams.team_id == match.away_team_id).first()

    grouped = {
        "home_team_id": match.home_team_id,
        "home_team_name": home_team.name if home_team else "Unknown",
        "away_team_id": match.away_team_id,
        "away_team_name": away_team.name if away_team else "Unknown",
        "home_team": defaultdict(list),
        "away_team": defaultdict(list)
    }

    for rating, role_name, team_id in ratings:
        team_key = (
            "home_team" if team_id == match.home_team_id
            else "away_team" if team_id == match.away_team_id
            else None
        )
        if not team_key:
            continue

        grouped[team_key][rating.player_id].append({
            "player_id": rating.player_id,
            "role_id": rating.role_id,
            "role_name": role_name,
            "rating": rating.rating,
            "defensive_performance": rating.defensive_performance,
            "offensive_contribution": rating.offensive_contribution,
            "dribbling_and_carrying": rating.dribbling_and_carrying,
            "playmaking": rating.playmaking,
            "reliability": rating.reliability,
            "discipline": rating.discipline,
            "created_at": rating.created_at
        })

    return grouped


@router.get(
    "/goalkeepers/match/{match_id}/grouped_by_team",
    response_model=dict,
    summary="Get Goalkeeper Ratings By Match Grouped By Team",
    description="Devuelve todas las valoraciones de porteros en un partido, agrupadas por equipo y jugador, incluyendo el nombre del rol."
)
def get_goalkeeper_ratings_by_match_grouped_by_team(match_id: int, db: Session = Depends(get_db)):
    match = db.query(Matches).filter(Matches.match_id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found.")

    ratings = (
        db.query(GoalkeeperRatings, Roles.name.label("role_name"), Players.team_id)
        .join(Roles, GoalkeeperRatings.role_id == Roles.role_id)
        .join(Players, GoalkeeperRatings.player_id == Players.player_id)
        .filter(GoalkeeperRatings.match_id == match_id)
        .all()
    )

    home_team = db.query(Teams).filter(Teams.team_id == match.home_team_id).first()
    away_team = db.query(Teams).filter(Teams.team_id == match.away_team_id).first()

    grouped = {
        "home_team_id": match.home_team_id,
        "home_team_name": home_team.name if home_team else "Unknown",
        "away_team_id": match.away_team_id,
        "away_team_name": away_team.name if away_team else "Unknown",
        "home_team": defaultdict(list),
        "away_team": defaultdict(list)
    }

    for rating, role_name, team_id in ratings:
        team_key = (
            "home_team" if team_id == match.home_team_id
            else "away_team" if team_id == match.away_team_id
            else None
        )
        if not team_key:
            continue

        grouped[team_key][rating.player_id].append({
            "player_id": rating.player_id,
            "role_id": rating.role_id,
            "role_name": role_name,
            "rating": rating.rating,
            "basic_performance": rating.basic_performance,
            "out_of_area_actions": rating.out_of_area_actions,
            "footwork": rating.footwork,
            "reliability": rating.reliability,
            "discipline": rating.discipline,
            "offensive_participation": rating.offensive_participation,
            "created_at": rating.created_at
        })

    return grouped

from fastapi import Query

from fastapi import Query

@router.get(
    "/distribution/details/role/{role_id}",
    summary="Get Detailed Rating Distribution By Role",
    description="Devuelve detalles de todos los ratings bajo un mismo rol (campo o portero), incluyendo jugador, partido, rival y resultado.",
)
def get_rating_distribution_details_by_role(
    role_id: int,
    league_id: Optional[int] = Query(None),
    team_id: Optional[int] = Query(None),
    player_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    is_goalkeeper_role = db.query(PositionRoles).filter(
        PositionRoles.role_id == role_id,
        PositionRoles.position_id == 1  # Se asume que 1 es portero
    ).first() is not None

    if is_goalkeeper_role:
        ratings = (
            db.query(
                GoalkeeperRatings.rating,
                GoalkeeperRatings.match_id,
                Matches.match_date,
                GoalkeeperRatings.player_id,
                Players.first_name,
                Players.last_name,
                Players.image_path,
                Teams.name.label("team_name"),
                Teams.team_id.label("team_id"),
                Matches.home_team_id,
                Matches.away_team_id,
                Matches.home_score,
                Matches.away_score,
                Roles.role_id,
                Roles.name.label("role_name"),
                Matches.match_code,
            )
            .join(Players, GoalkeeperRatings.player_id == Players.player_id)
            .join(Teams, Players.team_id == Teams.team_id)
            .join(Matches, GoalkeeperRatings.match_id == Matches.match_id)
            .join(Roles, GoalkeeperRatings.role_id == Roles.role_id)
            .filter(GoalkeeperRatings.role_id == role_id)
            .filter(GoalkeeperRatings.rating.isnot(None))
        )
    else:
        ratings = (
            db.query(
                FieldPlayerRatings.rating,
                FieldPlayerRatings.match_id,
                Matches.match_date,
                FieldPlayerRatings.player_id,
                Players.first_name,
                Players.last_name,
                Players.image_path,
                Teams.name.label("team_name"),
                Teams.team_id.label("team_id"),
                Matches.home_team_id,
                Matches.away_team_id,
                Matches.home_score,
                Matches.away_score,
                Roles.role_id,
                Roles.name.label("role_name"),
                Matches.match_code,
            )
            .join(Players, FieldPlayerRatings.player_id == Players.player_id)
            .join(Teams, Players.team_id == Teams.team_id)
            .join(Matches, FieldPlayerRatings.match_id == Matches.match_id)
            .join(Roles, FieldPlayerRatings.role_id == Roles.role_id)
            .filter(FieldPlayerRatings.role_id == role_id)
            .filter(FieldPlayerRatings.rating.isnot(None))
        )

    if league_id:
        ratings = ratings.filter(Teams.league_id == league_id)
    if team_id:
        ratings = ratings.filter(Teams.team_id == team_id)
    if player_id:
        ratings = ratings.filter(Players.player_id == player_id)

    results = ratings.all()

    distribution = []

    for r in results:
        is_home = r.team_id == r.home_team_id
        rival_team_id = r.away_team_id if is_home else r.home_team_id
        rival_team = db.query(Teams).filter(Teams.team_id == rival_team_id).first()
        rival_name = rival_team.name if rival_team else "Desconocido"
        result_string = f"{r.home_score} - {r.away_score}"

        distribution.append({
            "player_id": r.player_id,
            "first_name": r.first_name,
            "last_name": r.last_name,
            "image_path": r.image_path,
            "team_name": r.team_name,
            "rating": float(r.rating),
            "match_id": r.match_id,
            "match_date": r.match_date.isoformat(),
            "match_code": r.match_code,
            "role_id": r.role_id,
            "role_name": r.role_name,
            "rival_team_name": rival_name,
            "result": result_string,
            "is_home": is_home,
        })

    return distribution


from sqlalchemy import func
from fastapi import Query

@router.get(
    "/rankings/players/top",
    summary="Top 10 jugadores (campo + portero)",
    description="Devuelve los 10 jugadores con mejor rating promedio. Requiere mínimo 15 valoraciones."
)
def get_top_players(
    role_id: Optional[int] = Query(None),
    team_id: Optional[int] = Query(None),
    player_id: Optional[int] = Query(None),
    league_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    return _get_ranked_players(db, role_id, team_id, player_id, league_id, ascending=False)

@router.get(
    "/rankings/players/bottom",
    summary="Bottom 10 jugadores (campo + portero)",
    description="Devuelve los 10 jugadores con peor rating promedio. Requiere mínimo 15 valoraciones."
)
def get_bottom_players(
    role_id: Optional[int] = Query(None),
    team_id: Optional[int] = Query(None),
    player_id: Optional[int] = Query(None),
    league_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    return _get_ranked_players(db, role_id, team_id, player_id, league_id, ascending=True)

def _get_ranked_players(db, role_id, team_id, player_id, league_id, ascending):
    # ─── Recolectar valoraciones ───
    field_ratings = (
        db.query(FieldPlayerRatings.player_id, FieldPlayerRatings.rating)
        .join(Players, FieldPlayerRatings.player_id == Players.player_id)
        .join(Teams, Players.team_id == Teams.team_id)
        .filter(FieldPlayerRatings.rating.isnot(None))
    )
    gk_ratings = (
        db.query(GoalkeeperRatings.player_id, GoalkeeperRatings.rating)
        .join(Players, GoalkeeperRatings.player_id == Players.player_id)
        .join(Teams, Players.team_id == Teams.team_id)
        .filter(GoalkeeperRatings.rating.isnot(None))
    )

    if role_id:
        field_ratings = field_ratings.filter(FieldPlayerRatings.role_id == role_id)
        gk_ratings = gk_ratings.filter(GoalkeeperRatings.role_id == role_id)

    if team_id:
        field_ratings = field_ratings.filter(Players.team_id == team_id)
        gk_ratings = gk_ratings.filter(Players.team_id == team_id)

    if player_id:
        field_ratings = field_ratings.filter(Players.player_id == player_id)
        gk_ratings = gk_ratings.filter(Players.player_id == player_id)

    if league_id:
        field_ratings = field_ratings.filter(Teams.league_id == league_id)
        gk_ratings = gk_ratings.filter(Teams.league_id == league_id)

    combined = {}
    for row in field_ratings.all() + gk_ratings.all():
        combined.setdefault(row.player_id, []).append(float(row.rating))

    # ─── Filtrar por mínimo 15 valoraciones ───
    player_averages = [
        (pid, sum(ratings) / len(ratings))
        for pid, ratings in combined.items()
        if len(ratings) >= 15
    ]

    if not player_averages:
        return []

    # ─── Obtener datos de jugador ───
    top_ids = [pid for pid, _ in sorted(player_averages, key=lambda x: x[1], reverse=not ascending)[:10]]

    detalles = (
        db.query(
            Players.player_id,
            Players.first_name,
            Players.last_name,
            Players.image_path,
            Teams.name.label("team_name")
        )
        .join(Teams, Players.team_id == Teams.team_id)
        .filter(Players.player_id.in_(top_ids))
        .all()
    )

    avg_map = dict(player_averages)
    resultado = [
        {
            "player_id": p.player_id,
            "first_name": p.first_name,
            "last_name": p.last_name,
            "team_name": p.team_name,
            "image_path": p.image_path,
            "avg_rating": round(avg_map[p.player_id], 2)
        }
        for p in detalles
    ]

    return sorted(resultado, key=lambda x: x["avg_rating"], reverse=not ascending)
