# backend/app/api/recommendation.py
"""
Optimal lineup endpoint: ahora las formaciones usan las mismas abreviaturas
que tu base de datos de posiciones, de modo que en el JSON final veas
'DM' en lugar de 'CM_MCD' y 'AM' en lugar de 'CM_CAM'.
"""
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Set

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Float, func
from sqlalchemy.orm import Session

from backend.app.db.database import SessionLocal
from backend.app.db.models import (
    Players,
    FieldPlayerRatings,
    GoalkeeperRatings,
    Matches,
    Roles,
    Stats,
)

router = APIRouter()

# ───────────────────────── DB DEPENDENCY ─────────────────────────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ───────────────────── ROLE MAPS & FALLBACKS ─────────────────────
# Mantenemos los mismos role_id que antes, pero en las formaciones
# usamos abreviaturas coincidentes con tu tabla de posiciones.
TACTICAL_ROLE_IDS: Dict[str, List[int]] = {
    # Porteros
    "GK": [1, 2],  # Portero tradicional y portero líbero

    # Defensores centrales
    "CB": [3, 4, 5, 6],  # Defensa central, defensa con salida, defensa seguro, líbero

    # Laterales izquierdos
    "LB": [7, 8, 9, 10, 11],  # Lateral clásico, carrilero, carrilero invertido, lateral defensivo, carrilero completo

    # Laterales derechos
    "RB": [7, 8, 9, 10, 11],  # Mismos IDs que LB (pueden ser ajustados si hay diferencias entre laterales)

    # Full Back (término general para laterales)
    "FB": [7, 8, 9, 10, 11],  # Incluye todos los tipos de laterales

    # Wing Back (carrileros)
    "WB": [8, 9, 11],  # Carrilero, carrilero invertido, carrilero completo

    # Defensor general
    "DF": [3, 4, 5, 6, 7, 8, 9, 10, 11],  # Incluye todas las variantes defensivas

    # Mediocentro defensivo
    "DM": [12, 13, 14, 15, 16, 17, 18, 19],  # Pivote defensivo, recuperador, organizador retrasado, regista, half back, segundo volante

    # Mediocentro
    "CM": [20, 21, 22, 23],  # Box-to-box, carrilero, mezzala, mediocentro central

    # Mediocampistas laterales
    "LM": [9, 24, 25, 26],  # Volante izquierdo, extremo invertido, creador de juego
    "RM": [10, 24, 25, 26],  # Volante derecho, extremo invertido, creador de juego

    # Volante (wide midfielder)
    "WM": [24, 25, 26],  # Extremo, extremo invertido, creador de juego

    # Mediapunta
    "AM": [27, 28, 29, 30, 31, 32],  # Mediapunta clásico, segundo delantero, avanzado, trequartista, enganche, raumdeuter

    # Mediocampista general
    "MF": [20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32],  # Incluye todos los tipos de mediocampistas

    # Extremos
    "LW": [33, 34, 35],  # Extremo clásico, interior, extremo defensivo
    "RW": [33, 34, 35],  # Mismos IDs que LW

    # Delanteros
    "FW": [36, 37, 38, 39, 40, 41],  # Delantero avanzado, retrasado, objetivo, cazagoles, presionante, falso nueve
}

FALLBACK_ORDER: Dict[str, List[str]] = {
    "GK": [],
    "CB": ["LB", "RB", "WB", "DF"],
    "LB": ["WB", "CB", "LM", "DM"],
    "RB": ["WB", "CB", "RM", "DM"],
    "FB": ["LB", "RB", "WB"],
    "DF": ["CB", "LB", "RB"],
    "WB": ["LB", "RB", "CB"],
    "DM": ["CM", "MF", "CB"],
    "CM": ["DM", "AM", "MF"],
    "LM": ["LW", "CM", "DM"],
    "RM": ["RW", "CM", "DM"],
    "WM": ["LM", "RM", "CM"],
    "AM": ["CM", "LM", "RM"], 
    "MF": ["CM", "DM", "AM"],
    "LW": ["LM", "FW", "RW"],
    "RW": ["RM", "FW", "LW"],
    "FW": ["LW", "RW", "AM"],
}

# ───────────────────────── FORMATIONS ────────────────────────────
FORMATIONS: Dict[str, Dict[str, int]] = {
    # Formaciones con 4 defensores
    "4-3-3":        {"GK": 1, "LB": 1, "CB": 2, "RB": 1, "CM": 1, "WM": 2, "LW": 1, "RW": 1, "FW": 1},
    "4-2-3-1":      {"GK": 1, "LB": 1, "CB": 2, "RB": 1, "DM": 2, "AM": 1, "LM": 1, "RM": 1, "FW": 1},
    "4-4-2":        {"GK": 1, "LB": 1, "CB": 2, "RB": 1, "LM": 1, "CM": 2, "RM": 1, "FW": 2},
    "4-4-2_diamond":{"GK": 1, "LB": 1, "CB": 2, "RB": 1, "DM": 1, "CM": 2, "AM": 1, "FW": 2},
    "4-1-4-1":      {"GK": 1, "LB": 1, "CB": 2, "RB": 1, "DM": 1, "LM": 1, "CM": 2, "RM": 1, "FW": 1},
    "4-3-2-1":      {"GK": 1, "LB": 1, "CB": 2, "RB": 1, "DM": 1, "CM": 2, "AM": 2, "FW": 1},
    "4-2-2-2":      {"GK": 1, "LB": 1, "CB": 2, "RB": 1, "DM": 2, "AM": 2, "FW": 2},
    "4-5-1":        {"GK": 1, "LB": 1, "CB": 2, "RB": 1, "LM": 1, "CM": 3, "RM": 1, "FW": 1},
    "4-2-4":        {"GK": 1, "LB": 1, "CB": 2, "RB": 1, "DM": 2, "LW": 1, "RW": 1, "FW": 2},

    # Formaciones con 3 defensores
    "3-4-3":        {"GK": 1, "CB": 3, "CM": 2, "LM": 1, "RM": 1, "LW": 1, "RW": 1, "FW": 1},
    "3-4-2-1":      {"GK": 1, "CB": 3, "DM": 2, "LM": 1, "RM": 1, "AM": 2, "FW": 1},
    "3-5-2":        {"GK": 1, "CB": 3, "CM": 3, "LM": 1, "RM": 1, "FW": 2},
    "3-2-4-1":      {"GK": 1, "CB": 3, "DM": 2, "LM": 1, "RM": 1, "CM": 2, "FW": 1},
    "3-2-2-3":      {"GK": 1, "CB": 3, "DM": 2, "AM": 2, "LW": 1, "RW": 1, "FW": 1},
    "3-1-4-2":      {"GK": 1, "CB": 3, "DM": 1, "CM": 2, "LM": 1, "RM": 1, "FW": 2},

    # Formaciones con 5 defensores
    "5-3-2":        {"GK": 1, "WB": 2, "CB": 3, "CM": 3, "FW": 2},
    "5-4-1":        {"GK": 1, "WB": 2, "CB": 3, "CM": 2, "AM": 1, "FW": 1},
    "5-2-3":        {"GK": 1, "WB": 2, "CB": 3, "CM": 2, "LW": 1, "RW": 1, "FW": 1},
}

# ───────────────────────── HELPERS ────────────────────────────────
def read_clusters_csv() -> pd.DataFrame:
    csv_path = Path(__file__).resolve().parent / "team_clusters.csv"
    try:
        df = pd.read_csv(csv_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"CSV read error: {exc}")
    if {"team_id", "cluster_id"} - set(df.columns):
        raise HTTPException(status_code=500, detail="CSV must contain team_id & cluster_id")
    return df

def build_candidates(
    db: Session, own_team_id: int, match_ids_subq
) -> Dict[str, List[Tuple[int, float, int]]]:
    """Lista de candidatos (player_id, avg_rating, role_id) por posición."""
    def avg_q(model):
        return (
            db.query(
                model.player_id,
                model.role_id,
                func.avg(model.rating.cast(Float)).label("avg_rating"),
            )
            .join(Players, Players.player_id == model.player_id)
            .filter(Players.team_id == own_team_id, model.match_id.in_(match_ids_subq))
            .group_by(model.player_id, model.role_id)
        )

    rows = avg_q(FieldPlayerRatings).all() + avg_q(GoalkeeperRatings).all()
    cand = defaultdict(list)
    for pid, rid, avg in rows:
        for pos, valid in TACTICAL_ROLE_IDS.items():
            if rid in valid:
                cand[pos].append((pid, avg, rid))
                break
    for pos in cand:
        cand[pos].sort(key=lambda x: x[1], reverse=True)
    return cand

def pull_from_candidates(
    cand: Dict[str, List[Tuple[int, float, int]]],
    pos: str,
    used: Set[int],
) -> Optional[Tuple[int, float, int]]:
    """Extrae el mejor jugador disponible para `pos`."""
    for i, (pid, avg, rid) in enumerate(cand.get(pos, [])):
        if pid not in used:
            cand[pos].pop(i)
            return pid, avg, rid
    return None

def choose_player(
    base_pos: str,
    cand: Dict[str, List[Tuple[int, float, int]]],
    used: Set[int],
    log: List[str],
) -> Optional[Tuple[int, float, int, str]]:
    """Selecciona jugador para base_pos o fallback según FALLBACK_ORDER."""
    pick = pull_from_candidates(cand, base_pos, used)
    if pick:
        pid, avg, rid = pick
        used.add(pid)
        return pid, avg, rid, base_pos

    for fb in FALLBACK_ORDER.get(base_pos, []):
        pick = pull_from_candidates(cand, fb, used)
        if pick:
            pid, avg, rid = pick
            used.add(pid)
            log.append(f"[{base_pos}] fallback → {fb}")
            return pid, avg, rid, fb
    return None

# ─────────────────────────── ENDPOINT ─────────────────────────────
@router.get(
    "/lineup/for/{own_team_id}/against/{rival_team_id}",
    summary="Devuelve todas las formaciones con tus abreviaturas DB",
)
def optimal_lineup(
    own_team_id: int,
    rival_team_id: int,
    db: Session = Depends(get_db),
):
    # 1) Clústeres
    clusters = read_clusters_csv()
    if rival_team_id not in clusters.team_id.values:
        raise HTTPException(status_code=404, detail="rival_team_id not in CSV")

    cluster_id = clusters.loc[clusters.team_id == rival_team_id, "cluster_id"].iloc[0]
    cluster_teams = clusters.loc[clusters.cluster_id == cluster_id, "team_id"].tolist()

    # 2) Partidos relevantes
    match_ids_subq = (
        db.query(Matches.match_id)
        .filter(
            (Matches.home_team_id.in_(cluster_teams)) | (Matches.away_team_id.in_(cluster_teams)),
            (Matches.home_team_id == own_team_id) | (Matches.away_team_id == own_team_id),
        )
        .subquery()
    )

    # 3) Candidatos y medias
    cand_global = build_candidates(db, own_team_id, match_ids_subq)
    position_means = {
        pos: (sum(avg for _, avg, _ in lst) / len(lst)) if lst else 1.0
        for pos, lst in cand_global.items()
    }
    role_names = {r.role_id: r.name for r in db.query(Roles).all()}

    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    log_dir = Path(__file__).resolve().parent / ".." / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    formations: List[Dict] = []
    all_player_ids: Set[int] = set()

    # 4) Evaluar cada formación
    for form_name, scheme in FORMATIONS.items():
        # expandir esquema a lista de posiciones
        positions = []
        for pos_key, count in scheme.items():
            positions += [pos_key] * count

        cand = {k: v[:] for k, v in cand_global.items()}
        used: Set[int] = set()
        log_lines = [f"=== {form_name} ==="]
        lineup: List[Dict] = []
        feasible = True

        for pos in positions:
            log_lines.append(f"[{pos}] picking")
            choice = choose_player(pos, cand, used, log_lines)
            if not choice:
                log_lines.append("!!! position unfillable")
                feasible = False
                break
            pid, avg, rid, src = choice
            norm = avg / max(position_means.get(src, 1.0), 1e-6)
            lineup.append({
                "position": pos,
                "source_position": src,
                "player_id": pid,
                "avg_rating": round(avg, 2),
                "normalized_rating": round(norm, 3),
                "role_id": rid,
                "role_name": role_names.get(rid, ""),
            })
            all_player_ids.add(pid)

        # guardar log
        log_path = log_dir / f"lineup_{ts}_{form_name}.txt"
        log_path.write_text("\n".join(log_lines), encoding="utf-8")
        if not feasible:
            continue

        avg_norm = sum(p["normalized_rating"] for p in lineup) / len(positions)
        formations.append({
            "formation": form_name,
            "average": round(avg_norm, 3),
            "lineup": lineup,
            "log": str(log_path),
        })

    if not formations:
        raise HTTPException(status_code=400, detail="No formation could be built")

    # 5) Enriquecer con datos de Players y Stats
    players = db.query(Players).filter(Players.player_id.in_(all_player_ids)).all()
    pmap = {p.player_id: p for p in players}
    agg_rows = (
        db.query(
            Stats.player_id,
            func.min(Stats.jersey_number).label("jersey_number"),
            func.sum(Stats.minutes_played).label("minutes_played"),
            func.sum(Stats.goals).label("goals"),
            func.sum(Stats.assists).label("assists"),
            func.sum(Stats.yellow_cards).label("yellow_cards"),
            func.sum(Stats.red_cards).label("red_cards"),
        )
        .filter(Stats.player_id.in_(all_player_ids))
        .group_by(Stats.player_id)
        .all()
    )
    agg_map = {r.player_id: r for r in agg_rows}

    for f in formations:
        for p in f["lineup"]:
            pl = pmap[p["player_id"]]
            stats = agg_map.get(p["player_id"])
            p.update({
                "name": f"{pl.first_name} {pl.last_name}",
                "image_path": pl.image_path,
                "jersey_number": stats.jersey_number if stats else None,
                "aggregated_stats": {
                    "minutes_played": (stats.minutes_played or 0) if stats else 0,
                    "goals": (stats.goals or 0) if stats else 0,
                    "assists": (stats.assists or 0) if stats else 0,
                    "yellow_cards": (stats.yellow_cards or 0) if stats else 0,
                    "red_cards": (stats.red_cards or 0) if stats else 0,
                },
            })

    # ordenar por average descendente
    formations.sort(key=lambda x: x["average"], reverse=True)

    return {
        "formations": formations,
        "best_formation": formations[0]["formation"],
        "best_average": formations[0]["average"],
    }
