from collections import defaultdict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session
from typing import List

from backend.app.db.database import SessionLocal
from backend.app.db.models import FieldPlayerRatings, GoalkeeperRatings, Matches, PlayerPositionsInMatch, Players, Positions, Roles, Teams, MatchMetrics
from backend.app.schemas.matches import MatchesBase
from backend.app.schemas.auxiliary_metrics import MatchMetricsBase

from fastapi import Query
from typing import Optional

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

@router.get("/rendered/all", summary="Get All Matches Rendered")
def get_all_rendered_matches(db: Session = Depends(get_db)):
    matches = db.query(Matches).all()
    results = []

    for match in matches:
        home_team = db.query(Teams).filter(Teams.team_id == match.home_team_id).first()
        away_team = db.query(Teams).filter(Teams.team_id == match.away_team_id).first()

        results.append({
            "match_id": match.match_id,
            "match_date": match.match_date,
            "home_team_id": home_team.team_id,
            "home_team_name": home_team.name,
            "home_team_image": home_team.image_path,
            "home_score": match.home_score,
            "home_manager": home_team.manager,
            "away_team_id": away_team.team_id,
            "away_team_name": away_team.name,
            "away_team_image": away_team.image_path,
            "away_score": match.away_score,
            "away_manager": away_team.manager,
        })

    return results

# Informacion completa para un partido.
@router.get(
    "/{match_id}/render-data",
    summary="Get Full Match Render Data",
    description="Devuelve todos los datos necesarios para pintar el campo: jugadores, posiciones, roles, valoraciones, equipos, resultado.",
)
def get_render_data(match_id: int, db: Session = Depends(get_db)):
    match = db.query(Matches).filter(Matches.match_id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found.")

    home_team = db.query(Teams).filter(Teams.team_id == match.home_team_id).first()
    away_team = db.query(Teams).filter(Teams.team_id == match.away_team_id).first()

    # Obtener valoraciones
    fpr = (
        db.query(FieldPlayerRatings, Players, Roles)
        .join(Players, FieldPlayerRatings.player_id == Players.player_id)
        .join(Roles, FieldPlayerRatings.role_id == Roles.role_id)
        .filter(FieldPlayerRatings.match_id == match_id)
        .all()
    )

    gkr = (
        db.query(GoalkeeperRatings, Players, Roles)
        .join(Players, GoalkeeperRatings.player_id == Players.player_id)
        .join(Roles, GoalkeeperRatings.role_id == Roles.role_id)
        .filter(GoalkeeperRatings.match_id == match_id)
        .all()
    )

    # Obtener posiciones jugadas
    raw_positions = (
        db.query(PlayerPositionsInMatch.player_id, Positions.abbreviation)
        .join(Positions, PlayerPositionsInMatch.position_id == Positions.position_id)
        .filter(PlayerPositionsInMatch.match_id == match_id)
        .all()
    )

    positions_by_player = defaultdict(list)
    for player_id, abbreviation in raw_positions:
        positions_by_player[player_id].append(abbreviation)

    def format_player(player, rating, role, type_):
        return {
            "player_id": player.player_id,
            "name": f"{player.first_name} {player.last_name}",
            "team_id": player.team_id,
            "role_name": role.name,
            "rating": rating.rating,
            "positions": positions_by_player.get(player.player_id, []),
            "type": type_,
        }

    players_data = []

    for rating, player, role in fpr:
        players_data.append(format_player(player, rating, role, "fieldplayer"))

    for rating, player, role in gkr:
        players_data.append(format_player(player, rating, role, "goalkeeper"))

    return {
        "match_id": match.match_id,
        "date": match.match_date,
        "stadium": match.stadium,
        "home_team": {
            "team_id": home_team.team_id,
            "name": home_team.name,
            "manager": home_team.manager,
            "score": match.home_score,
        },
        "away_team": {
            "team_id": away_team.team_id,
            "name": away_team.name,
            "manager": away_team.manager,
            "score": match.away_score,
        },
        "players": players_data
    }

@router.get("/date-range")
def get_match_date_range(db: Session = Depends(get_db)):
    min_date = db.query(func.min(Matches.match_date)).filter(
        Matches.match_date.isnot(None),
        Matches.match_date != "0000-00-00"
    ).scalar()

    max_date = db.query(func.max(Matches.match_date)).filter(
        Matches.match_date.isnot(None),
        Matches.match_date != "0000-00-00"
    ).scalar()

    return {
        "min": min_date.strftime("%Y-%m-%d") if min_date else "",
        "max": max_date.strftime("%Y-%m-%d") if max_date else ""
    }

@router.get("/distinct-scores")
def get_distinct_scores(db: Session = Depends(get_db)):
    results = db.query(Matches.home_score, Matches.away_score).filter(
        Matches.home_score.isnot(None),
        Matches.away_score.isnot(None)
    ).distinct().all()

    formatted = []
    for h, a in results:
        if isinstance(h, int) and isinstance(a, int):
            formatted.append(f"{h}-{a}")

    return sorted(set(formatted))

@router.get("/filter")
def filter_matches(
    league_id: Optional[int] = Query(None),
    team_id: Optional[int] = Query(None),
    from_date: Optional[str] = Query(None),
    to_date: Optional[str] = Query(None),
    score: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Matches).join(Teams, Matches.home_team_id == Teams.team_id)

    if league_id:
        query = query.filter(Teams.league_id == league_id)

    if team_id:
        query = query.filter(
            or_(Matches.home_team_id == team_id, Matches.away_team_id == team_id)
        )

    if from_date:
        query = query.filter(Matches.match_date >= from_date)

    if to_date:
        query = query.filter(Matches.match_date <= to_date)

    if score:
        try:
            home_score, away_score = map(int, score.split("-"))
            query = query.filter(
                and_(Matches.home_score == home_score, Matches.away_score == away_score)
            )
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid score format. Use 'X-Y'.")

    results = []
    for match in query.order_by(Matches.match_date.desc()).all():
        home_team = db.query(Teams).filter(Teams.team_id == match.home_team_id).first()
        away_team = db.query(Teams).filter(Teams.team_id == match.away_team_id).first()

        results.append({
            "match_id": match.match_id,
            "match_date": match.match_date,
            "home_team_id": home_team.team_id,
            "home_team_name": home_team.name,
            "home_team_image": home_team.image_path,
            "home_score": match.home_score,
            "home_manager": home_team.manager,
            "away_team_id": away_team.team_id,
            "away_team_name": away_team.name,
            "away_team_image": away_team.image_path,
            "away_score": match.away_score,
            "away_manager": away_team.manager,
        })

    return results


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