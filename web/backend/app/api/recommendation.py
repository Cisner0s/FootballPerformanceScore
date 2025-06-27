# backend/app/api/recommendation.py
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional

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
    Stats,  # para jersey_number y totales
)

router = APIRouter()

# ────────────────────────── DB DEPENDENCY ──────────────────────────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ───────────────────── ROLE MAPS Y FALLBACKS ───────────────────────
TACTICAL_ROLE_IDS: Dict[str, List[int]] = {
    "GK": [1, 2],
    "CB": [3, 4, 5, 6],
    "LB": [7, 8, 9, 10, 11],
    "RB": [7, 8, 9, 10, 11],
    "CM": [12, 13, 14, 15, 16, 17, 18, 19, 20, 21],
    "LM": [22, 23, 24, 25, 26],
    "RM": [22, 23, 24, 25, 26],
    "LW": [33, 34, 35],
    "RW": [33, 34, 35],
    "FW": [28, 32, 36, 37, 38, 39, 40, 41],
}

FALLBACK_ORDER: Dict[str, List[str]] = {
    "GK": [],
    "CB": ["LB", "RB", "CM"],
    "LB": ["RB", "CB", "LM", "CM"],
    "RB": ["LB", "CB", "RM", "CM"],
    "CM": ["LM", "RM", "CB"],
    "LM": ["LW", "CM", "LB"],
    "RM": ["RW", "CM", "RB"],
    "LW": ["LM", "FW", "RW", "CM"],
    "RW": ["RM", "FW", "LW", "CM"],
    "FW": ["LW", "RW", "CM", "CB"],
}

# alias → posición base
CM_ALIAS = {"CM_CAM": "CM", "CM_MCD": "CM"}

# ──────────────────────── FORMACIONES ──────────────────────────────
FORMATIONS: Dict[str, Dict[str, int]] = {
    "4-3-3":       {"GK":1,"LB":1,"CB":2,"RB":1,"CM":3,"LW":1,"RW":1,"FW":1},
    "4-2-3-1":     {"GK":1,"LB":1,"CB":2,"RB":1,"CM":2,"LW":1,"RW":1,"CM_CAM":1,"FW":1},
    "4-4-2":       {"GK":1,"LB":1,"CB":2,"RB":1,"LM":1,"CM":2,"RM":1,"FW":2},
    "4-4-2_diamond":{"GK":1,"LB":1,"CB":2,"RB":1,"CM_MCD":1,"CM":2,"CM_CAM":1,"FW":2},
    "4-1-4-1":     {"GK":1,"LB":1,"CB":2,"RB":1,"CM_MCD":1,"CM":4,"FW":1},
    "4-3-2-1":     {"GK":1,"LB":1,"CB":2,"RB":1,"CM":3,"CM_CAM":2,"FW":1},
    "4-2-2-2":     {"GK":1,"LB":1,"CB":2,"RB":1,"CM":2,"CM_CAM":2,"FW":2},
    "4-5-1":       {"GK":1,"LB":1,"CB":2,"RB":1,"LM":1,"CM":3,"RM":1,"FW":1},
    "4-2-4":       {"GK":1,"LB":1,"CB":2,"RB":1,"CM":2,"LW":1,"RW":1,"FW":2},
    "3-4-3":       {"GK":1,"CB":3,"CM":2,"LM":1,"RM":1,"LW":1,"RW":1,"FW":1},
    "3-4-2-1":     {"GK":1,"CB":3,"CM":2,"LM":1,"RM":1,"CM_CAM":2,"FW":1},
    "3-5-2":       {"GK":1,"CB":3,"CM":3,"LM":1,"RM":1,"FW":2},
    "3-2-4-1":     {"GK":1,"CB":3,"CM":2,"LM":1,"RM":1,"CM_CAM":2,"FW":1},
    "3-2-2-3":     {"GK":1,"CB":3,"CM":2,"CM_CAM":2,"LW":1,"RW":1,"FW":1},
    "3-1-4-2":     {"GK":1,"CB":3,"CM_MCD":1,"CM":2,"LM":1,"RM":1,"FW":2},
    "5-3-2":       {"GK":1,"LB":1,"RB":1,"CB":3,"CM":3,"FW":2},
    "5-4-1":       {"GK":1,"LB":1,"RB":1,"CB":3,"LM":1,"CM":2,"RM":1,"FW":1},
    "5-2-3":       {"GK":1,"LB":1,"RB":1,"CB":3,"CM":2,"LW":1,"RW":1,"FW":1},
}

# ──────────────────────── HELPERS ──────────────────────────────────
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
    """Devuelve lista de candidatos (player_id, rating, role_id) por posición táctica."""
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
    # ordenar por rating descendente
    for pos in cand:
        cand[pos].sort(key=lambda x: x[1], reverse=True)
    return cand


def pull_from_candidates(
    cand: Dict[str, List[Tuple[int, float, int]]], pos: str, used: set
) -> Optional[Tuple[int, float, int]]:
    """Extrae el mejor jugador disponible para una posición, evitando duplicados."""
    for i, (pid, avg, rid) in enumerate(cand.get(pos, [])):
        if pid not in used:
            cand[pos].pop(i)
            return pid, avg, rid
    return None


def choose_player(
    base_pos: str,
    cand: Dict[str, List[Tuple[int, float, int]]],
    used: set,
    log_lines: List[str],
) -> Optional[Tuple[int, float, int, str]]:
    """Selecciona jugador para una posición: titular o fallback."""
    pick = pull_from_candidates(cand, base_pos, used)
    if pick:
        pid, avg, rid = pick
        used.add(pid)
        return pid, avg, rid, base_pos

    # recorrer fallback
    for fb in FALLBACK_ORDER[base_pos]:
        pick = pull_from_candidates(cand, fb, used)
        if pick:
            pid, avg, rid = pick
            used.add(pid)
            log_lines.append(f" [{base_pos}] fallback → {fb}")
            return pid, avg, rid, fb
    return None


# ─────────────────────────── ENDPOINT ────────────────────────────────
@router.get(
    "/recommendation/lineup/for/{own_team_id}/against/{rival_team_id}",
    summary="Optimal formation & lineup vs rival",
)
def optimal_lineup(
    own_team_id: int,
    rival_team_id: int,
    db: Session = Depends(get_db),
):
    # 1) Identificar clúster
    clusters = read_clusters_csv()
    if rival_team_id not in clusters.team_id.values:
        raise HTTPException(status_code=404, detail="rival_team_id not in CSV")

    cluster_id = clusters.loc[clusters.team_id == rival_team_id, "cluster_id"].iloc[0]
    cluster_teams = clusters.loc[clusters.cluster_id == cluster_id, "team_id"].tolist()

    # 2) Partidos relevantes (nuestro equipo vs equipos del clúster)
    match_ids_subq = (
        db.query(Matches.match_id)
        .filter(
            (Matches.home_team_id.in_(cluster_teams))
            | (Matches.away_team_id.in_(cluster_teams)),
            (Matches.home_team_id == own_team_id)
            | (Matches.away_team_id == own_team_id),
        )
        .subquery()
    )

    # 3) Candidatos y medias por posición
    cand_global = build_candidates(db, own_team_id, match_ids_subq)
    position_means = {
        pos: (sum(avg for _, avg, _ in lst) / len(lst)) if lst else 1.0
        for pos, lst in cand_global.items()
    }

    role_names = {r.role_id: r.name for r in db.query(Roles).all()}

    best_avg, best_form, best_lineup, best_log = -1.0, None, None, None
    averages_norm: Dict[str, float] = {}

    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    log_dir = Path(__file__).resolve().parent / ".." / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    # 4) Evaluar cada formación
    for form_name, scheme in FORMATIONS.items():
        total_required = sum(scheme.values())
        scheme_expanded = defaultdict(int)
        # alias a CM
        for p, n in scheme.items():
            scheme_expanded[CM_ALIAS.get(p, p)] += n

        cand = {k: v[:] for k, v in cand_global.items()}  # copia superficial
        used: set = set()
        lineup: List[Dict] = []
        log: List[str] = [f"=== {form_name} ==="]
        feasible = True

        for pos, need in scheme_expanded.items():
            log.append(f"\n[{pos}] need {need}")
            cand_str = ", ".join(
                f"{pid}({rid}) {avg:.2f}" for pid, avg, rid in cand.get(pos, [])
            ) or "—"
            log.append(f"  candidates: {cand_str}")

            for _ in range(need):
                choice = choose_player(pos, cand, used, log)
                if not choice:
                    log.append("  !!! position unfillable\n")
                    feasible = False
                    break
                pid, avg, rid, src = choice
                norm = avg / max(position_means.get(src, 1.0), 1e-6)
                lineup.append(
                    {
                        "position": pos,
                        "source_position": src,
                        "player_id": pid,
                        "avg_rating": round(avg, 2),
                        "normalized_rating": round(norm, 3),
                        "role_id": rid,
                        "role_name": role_names.get(rid, ""),
                    }
                )
                log.append(
                    f"  ✔ {pid} role {rid} raw {avg:.2f} norm {norm:.2f} (src {src})"
                )
            if not feasible:
                break

        log_path = log_dir / f"lineup_{ts}_{form_name}.txt"
        log_path.write_text("\n".join(log), encoding="utf-8")

        if not feasible:
            continue

        team_norm_avg = sum(p["normalized_rating"] for p in lineup) / total_required
        averages_norm[form_name] = round(team_norm_avg, 3)

        if team_norm_avg > best_avg:
            best_avg = team_norm_avg
            best_form = form_name
            best_lineup = lineup
            best_log = log_path

    if not best_lineup:
        raise HTTPException(status_code=400, detail="No formation could be built.")

    # ── enriquecer con nombre, foto, dorsal y stats totales
    ids = [p["player_id"] for p in best_lineup]
    players = db.query(Players).filter(Players.player_id.in_(ids)).all()
    pmap = {p.player_id: p for p in players}

    # totales en Stats
    agg_rows = (
        db.query(
            Stats.player_id,
            func.min(Stats.jersey_number).label("jersey_number"),  # un dorsal
            func.sum(Stats.minutes_played).label("minutes"),       # totales
            func.sum(Stats.goals).label("goals"),
            func.sum(Stats.assists).label("assists"),
            func.sum(Stats.yellow_cards).label("yellows"),
            func.sum(Stats.red_cards).label("reds"),
        )
        .filter(Stats.player_id.in_(ids))
        .group_by(Stats.player_id)
        .all()
    )
    agg_map = {r.player_id: r for r in agg_rows}

    for p in best_lineup:
        pl = pmap[p["player_id"]]
        agg = agg_map.get(p["player_id"])
        p.update(
            {
                "name": f"{pl.first_name} {pl.last_name}",
                "image_path": pl.image_path,
                "jersey_number": agg.jersey_number if agg else None,
                "aggregated_stats": {
                    "minutes_played": agg.minutes or 0 if agg else 0,
                    "goals": agg.goals or 0 if agg else 0,
                    "assists": agg.assists or 0 if agg else 0,
                    "yellow_cards": agg.yellows or 0 if agg else 0,
                    "red_cards": agg.reds or 0 if agg else 0,
                },
            }
        )

    return {
        "best_formation": best_form,
        "best_average": round(best_avg, 3),
        "lineup": best_lineup,
        "all_formations_average": averages_norm,
        "debug_log": str(best_log) if best_log else None,
    }
