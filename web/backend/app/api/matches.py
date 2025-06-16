from collections import defaultdict
import os
from fastapi import APIRouter, Depends, HTTPException
from openai import OpenAI
from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session
from typing import List

from backend.app.db.database import SessionLocal
from backend.app.db.models import FieldPlayerRatings, GoalkeeperRatings, Matches, PlayerPositionsInMatch, Players, PositionRoles, Positions, Roles, Stats, Teams, MatchMetrics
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

@router.get(
    "/{match_id}/render-data",
    summary="Get Full Match Render Data",
    description="Devuelve todos los datos necesarios para pintar el campo: jugadores, posiciones, roles por posición, valoraciones, equipos, resultado.",
)
def get_render_data(match_id: int, db: Session = Depends(get_db)):
    match = db.query(Matches).filter(Matches.match_id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found.")

    home_team = db.query(Teams).filter(Teams.team_id == match.home_team_id).first()
    away_team = db.query(Teams).filter(Teams.team_id == match.away_team_id).first()

    raw_positions = (
        db.query(
            PlayerPositionsInMatch.player_id,
            Positions.position_id,
            Positions.abbreviation
        )
        .join(Positions, PlayerPositionsInMatch.position_id == Positions.position_id)
        .filter(PlayerPositionsInMatch.match_id == match_id)
        .all()
    )

    positions_map = defaultdict(list)
    position_ids_map = defaultdict(set)
    for player_id, position_id, abbr in raw_positions:
        positions_map[player_id].append({"position_id": position_id, "abbreviation": abbr})
        position_ids_map[player_id].add(position_id)

    position_roles = (
        db.query(PositionRoles, Roles)
        .join(Roles, PositionRoles.role_id == Roles.role_id)
        .all()
    )
    roles_by_position = defaultdict(list)
    for pr, role in position_roles:
        roles_by_position[pr.position_id].append({
            "role_id": role.role_id,
            "role_name": role.name,
            "role_name_es": role.name_es
        })

    field_ratings = (
        db.query(FieldPlayerRatings, Players, Stats)
        .join(Players, FieldPlayerRatings.player_id == Players.player_id)
        .outerjoin(
            Stats,
            (Stats.player_id == FieldPlayerRatings.player_id) & (Stats.match_id == FieldPlayerRatings.match_id)
        )
        .filter(FieldPlayerRatings.match_id == match_id)
        .all()
    )

    gk_ratings = (
        db.query(GoalkeeperRatings, Players, Stats)
        .join(Players, GoalkeeperRatings.player_id == Players.player_id)
        .outerjoin(
            Stats,
            (Stats.player_id == GoalkeeperRatings.player_id) & (Stats.match_id == GoalkeeperRatings.match_id)
        )
        .filter(GoalkeeperRatings.match_id == match_id)
        .all()
    )

    players_data = {}

    for rating, player, stats in field_ratings:
        pid = player.player_id
        if pid not in players_data:
            players_data[pid] = {
                "player_id": pid,
                "name": f"{player.first_name} {player.last_name}",
                "image_path": player.image_path,
                "team_id": player.team_id,
                "type": "fieldplayer",
                "positions": [],
                "stats": {
                    "stats_id": stats.stats_id if stats else None,
                    "jersey_number": stats.jersey_number if stats else None,
                    "minutes_played": stats.minutes_played if stats else None,
                    "goals": stats.goals if stats else None,
                    "assists": stats.assists if stats else None,
                    "yellow_cards": stats.yellow_cards if stats else None,
                    "red_cards": stats.red_cards if stats else None,
                    "created_at": stats.created_at.isoformat() if stats and stats.created_at else None,
                },
                "ratings": {
                    "defensive_performance": float(rating.defensive_performance) if rating.defensive_performance is not None else None,
                    "offensive_contribution": float(rating.offensive_contribution) if rating.offensive_contribution is not None else None,
                    "dribbling_and_carrying": float(rating.dribbling_and_carrying) if rating.dribbling_and_carrying is not None else None,
                    "playmaking": float(rating.playmaking) if rating.playmaking is not None else None,
                    "reliability": float(rating.reliability) if rating.reliability is not None else None,
                    "discipline": float(rating.discipline) if rating.discipline is not None else None,
                }
            }

        for pos in positions_map.get(pid, []):
            pos_id = pos["position_id"]
            abbr = pos["abbreviation"]

            existing = next((p for p in players_data[pid]["positions"] if p["abbreviation"] == abbr), None)
            if not existing:
                players_data[pid]["positions"].append({
                    "abbreviation": abbr,
                    "roles": []
                })
                existing = players_data[pid]["positions"][-1]

            for role in roles_by_position[pos_id]:
                if role["role_id"] == rating.role_id:
                    existing["roles"].append({
                        "role_id": role["role_id"],
                        "role_name": role["role_name"],
                        "role_name_es": role["role_name_es"],
                        "rating": float(rating.rating)
                    })

    for rating, player, stats in gk_ratings:
        pid = player.player_id
        if pid not in players_data:
            players_data[pid] = {
                "player_id": pid,
                "name": f"{player.first_name} {player.last_name}",
                "image_path": player.image_path,
                "team_id": player.team_id,
                "type": "goalkeeper",
                "positions": [],
                "stats": {
                    "stats_id": stats.stats_id if stats else None,
                    "jersey_number": stats.jersey_number if stats else None,
                    "minutes_played": stats.minutes_played if stats else None,
                    "goals": stats.goals if stats else None,
                    "assists": stats.assists if stats else None,
                    "yellow_cards": stats.yellow_cards if stats else None,
                    "red_cards": stats.red_cards if stats else None,
                    "created_at": stats.created_at.isoformat() if stats and stats.created_at else None,
                },
                "ratings": {
                    "basic_performance": float(rating.basic_performance) if rating.basic_performance is not None else None,
                    "out_of_area_actions": float(rating.out_of_area_actions) if rating.out_of_area_actions is not None else None,
                    "footwork": float(rating.footwork) if rating.footwork is not None else None,
                    "reliability": float(rating.reliability) if rating.reliability is not None else None,
                    "discipline": float(rating.discipline) if rating.discipline is not None else None,
                    "offensive_participation": float(rating.offensive_participation) if rating.offensive_participation is not None else None,
                }
            }

        for pos in positions_map.get(pid, []):
            pos_id = pos["position_id"]
            abbr = pos["abbreviation"]

            existing = next((p for p in players_data[pid]["positions"] if p["abbreviation"] == abbr), None)
            if not existing:
                players_data[pid]["positions"].append({
                    "abbreviation": abbr,
                    "roles": []
                })
                existing = players_data[pid]["positions"][-1]

            for role in roles_by_position[pos_id]:
                if role["role_id"] == rating.role_id:
                    existing["roles"].append({
                        "role_id": role["role_id"],
                        "role_name": role["role_name"],
                        "role_name_es": role["role_name_es"],
                        "rating": float(rating.rating)
                    })

    return {
        "match_id": match.match_id,
        "date": match.match_date,
        "stadium": match.stadium,
        "home_team": {
            "team_id": home_team.team_id,
            "name": home_team.name,
            "manager": home_team.manager,
            "image_path": home_team.image_path,
            "score": match.home_score,
        },
        "away_team": {
            "team_id": away_team.team_id,
            "name": away_team.name,
            "manager": away_team.manager,
            "image_path": away_team.image_path,
            "score": match.away_score,
        },
        "players": list(players_data.values())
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


@router.get("/by_team_and_result")
def get_matches_by_team_and_result(
    team_id: int,
    result: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    min_goals_for: Optional[int] = None,
    db: Session = Depends(get_db)
):
    matches = db.query(Matches).filter(
        or_(
            Matches.home_team_id == team_id,
            Matches.away_team_id == team_id
        )
    )

    if from_date:
        matches = matches.filter(Matches.match_date >= from_date)
    if to_date:
        matches = matches.filter(Matches.match_date <= to_date)

    matches = matches.all()

    def is_win(m):
        return (m.home_team_id == team_id and m.home_score > m.away_score) or \
               (m.away_team_id == team_id and m.away_score > m.home_score)

    def is_loss(m):
        return (m.home_team_id == team_id and m.home_score < m.away_score) or \
               (m.away_team_id == team_id and m.away_score < m.home_score)

    def is_draw(m):
        return m.home_score == m.away_score

    if result == "win":
        matches = [m for m in matches if is_win(m)]
    elif result == "loss":
        matches = [m for m in matches if is_loss(m)]
    elif result == "draw":
        matches = [m for m in matches if is_draw(m)]

    if min_goals_for:
        matches = [m for m in matches if (
            (m.home_team_id == team_id and m.home_score >= min_goals_for) or
            (m.away_team_id == team_id and m.away_score >= min_goals_for)
        )]

    result_list = []
    for m in matches:
        home = db.query(Teams).filter(Teams.team_id == m.home_team_id).first()
        away = db.query(Teams).filter(Teams.team_id == m.away_team_id).first()

        result_list.append({
            "match_id": m.match_id,
            "match_date": m.match_date,
            "home_team_name": home.name,
            "home_team_image": home.image_path,
            "home_score": m.home_score,
            "away_team_name": away.name,
            "away_team_image": away.image_path,
            "away_score": m.away_score,
        })

    return result_list

@router.get("/summary_by_team")
def get_summary_by_team(team_id: int, db: Session = Depends(get_db)):
    team = db.query(Teams).filter(Teams.team_id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    matches = db.query(Matches).filter(
        or_(
            Matches.home_team_id == team_id,
            Matches.away_team_id == team_id
        )
    ).all()

    total = len(matches)
    wins = draws = losses = gf_total = ga_total = 0

    for m in matches:
        is_home = m.home_team_id == team_id
        gf = m.home_score if is_home else m.away_score
        ga = m.away_score if is_home else m.home_score

        gf_total += gf
        ga_total += ga

        if gf > ga:
            wins += 1
        elif gf == ga:
            draws += 1
        else:
            losses += 1

    if total == 0:
        return { "summary": f"No se encontraron partidos registrados para {team.name}." }

    return {
        "summary": (
            f"{team.name} ha disputado {total} partido{'s' if total > 1 else ''}, "
            f"con {wins} victoria{'s' if wins != 1 else ''}, "
            f"{draws} empate{'s' if draws != 1 else ''} y "
            f"{losses} derrota{'s' if losses != 1 else ''}. "
            f"Ha marcado {gf_total} gol{'es' if gf_total != 1 else ''} "
            f"y ha recibido {ga_total}."
        )
    }

@router.get("/opinion_by_team")
def get_opinion_by_team(team_id: int, db: Session = Depends(get_db)):
    team = db.query(Teams).filter(Teams.team_id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    matches = db.query(Matches).filter(
        or_(
            Matches.home_team_id == team_id,
            Matches.away_team_id == team_id
        )
    ).all()

    total = len(matches)
    wins = draws = losses = gf_total = ga_total = 0

    for m in matches:
        is_home = m.home_team_id == team_id
        gf = m.home_score if is_home else m.away_score
        ga = m.away_score if is_home else m.home_score

        gf_total += gf
        ga_total += ga

        if gf > ga:
            wins += 1
        elif gf == ga:
            draws += 1
        else:
            losses += 1

    if total == 0:
        return {
            "summary": f"No se encontraron partidos registrados para {team.name}.",
            "opinion": f"No es posible emitir una valoración sobre {team.name} sin datos suficientes."
        }

    summary_text = (
        f"{team.name} ha disputado {total} partido{'s' if total != 1 else ''}, "
        f"con {wins} victoria{'s' if wins != 1 else ''}, "
        f"{draws} empate{'s' if draws != 1 else ''} y "
        f"{losses} derrota{'s' if losses != 1 else ''}. "
        f"Ha marcado {gf_total} gol{'es' if gf_total != 1 else ''} "
        f"y ha recibido {ga_total}."
    )

    # GPT evaluation
    try:
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        prompt = (
            "Eres un experto en análisis de fútbol. Dado este resumen estadístico de un equipo, "
            "haz una valoración cualitativa del rendimiento, comparándolo con el nivel histórico "
            "del equipo si es posible.\n\n"
            "Resumen:\n"
            f"{summary_text}\n\n"
            "Respuesta:"
        )

        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                { "role": "system", "content": "Analista deportivo experto" },
                { "role": "user", "content": prompt }
            ]
        )

        opinion = response.choices[0].message.content.strip()

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generando valoración: {e}")

    return {
        "summary": summary_text,
        "opinion": opinion
    }