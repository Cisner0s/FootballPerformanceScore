# Reejecutar tras el reset del entorno
import matplotlib.pyplot as plt
import pandas as pd
import os
from math import log1p
from field_player_rating_system.calculator.playmaking import (
    calculate_precision_score,
    calculate_progression_score,
    calculate_construction_score,
    calculate_creativity_score,
    calculate_distribution_score,
)
from field_player_rating_system.config.playmaking_internal_weights import PLAYMAKING_WEIGHTS_BY_ROLE
from field_player_rating_system.data.db_connection import get_db_cursor

# Seleccionar rol y su ID
role = "false_nine"
role_id = 41
output_dir = "playmaking_component_contributions"
os.makedirs(output_dir, exist_ok=True)

# Obtener pesos
weights = PLAYMAKING_WEIGHTS_BY_ROLE[role]

# Query SQL
query = f"""
    SELECT
        sp.pass_completion_pct,
        sp.passes_completed,
        sp.passes_attempted,
        sp.pass_completion_pct_medium,
        sp.pass_completion_pct_long,
        sp.passes_completed_medium,
        sp.passes_completed_long,
        sp.passes_into_final_third,
        sp.progressive_passes,
        sp.passes_progressive_distance,
        sp.key_passes,
        sp.expected_assists,
        spt.passes_switches,
        sp.crosses_into_penalty_area,
        spt.through_balls,
        tm1.metric_value AS normalized_avg_possession,
        tm2.metric_value AS match_pressure,
        tm3.metric_value AS normalized_team_avg_progressive_passes,
        tm4.metric_value AS normalized_team_offensive_efficiency,
        tm5.metric_value AS normalized_team_difficulty_index,
        spt.passes_blocked
    FROM stats_passing sp
    JOIN stats_pass_types spt ON spt.stats_id = sp.stats_id
    JOIN stats s ON s.stats_id = sp.stats_id
    JOIN players p ON p.player_id = s.player_id
    JOIN teams t ON t.team_id = p.team_id
    JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
    JOIN position_roles pr ON pr.position_id = ppim.position_id
    LEFT JOIN team_metrics tm1 ON tm1.team_id = t.team_id AND tm1.league_id = t.league_id AND tm1.metric_name = 'normalized_avg_possession'
    LEFT JOIN match_metrics tm2 ON tm2.match_id = s.match_id AND tm2.metric_name = 'match_pressure'
    LEFT JOIN team_metrics tm3 ON tm3.team_id = t.team_id AND tm3.league_id = t.league_id AND tm3.metric_name = 'normalized_team_avg_progressive_passes'
    LEFT JOIN team_metrics tm4 ON tm4.team_id = t.team_id AND tm4.league_id = t.league_id AND tm4.metric_name = 'normalized_team_offensive_efficiency'
    LEFT JOIN team_metrics tm5 ON tm5.team_id = t.team_id AND tm5.league_id = t.league_id AND tm5.metric_name = 'normalized_team_difficulty_index'
    WHERE pr.role_id = {role_id}
    LIMIT 500;
"""

# Extraer y calcular
components = []
with get_db_cursor() as (cursor, _):
    cursor.execute(query)
    rows = cursor.fetchall()

    for row in rows:
        stats = {key: row[key] for key in row.keys()}
        precision = calculate_precision_score(stats)
        progression = calculate_progression_score(stats)
        construction = calculate_construction_score(stats)
        creativity = calculate_creativity_score(stats)
        distribution = calculate_distribution_score(stats)

        total = (
            weights["precision"] * precision +
            weights["progression"] * progression +
            weights["construction"] * construction +
            weights["creativity"] * creativity +
            weights["distribution"] * distribution
        )

        components.append({
            "Precision": weights["precision"] * precision,
            "Progression": weights["progression"] * progression,
            "Construction": weights["construction"] * construction,
            "Creativity": weights["creativity"] * creativity,
            "Distribution": weights["distribution"] * distribution,
            "Total": total
        })

# Convertir a DataFrame para graficar
df = pd.DataFrame(components)

# Graficar
plt.figure(figsize=(12, 6))
plt.stackplot(range(len(df)), df[["Precision", "Progression", "Construction", "Creativity", "Distribution"]].T,
              labels=["Precision", "Progression", "Construction", "Creativity", "Distribution"])
plt.title(f"Playmaking Component Contribution for Role: {role}")
plt.xlabel("Player Instances")
plt.ylabel("Score Contribution")
plt.legend(loc="upper right")
plt.grid(True, linestyle='--', alpha=0.7)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, f"{role}_contribution_stackplot.png"))
plt.close()
