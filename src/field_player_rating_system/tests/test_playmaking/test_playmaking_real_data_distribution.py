import os
import matplotlib.pyplot as plt
from field_player_rating_system.data.db_connection import get_db_cursor
from field_player_rating_system.calculator.playmaking import calculate_playmaking

# Crear carpeta de salida si no existe
output_dir = "playmaking_distributions"
os.makedirs(output_dir, exist_ok=True)

# Diccionario ya definido
ROLE_IDS = {
    "central_defender": 3,
    "ball_playing_defender": 4,
    "no_nonsense_center_back": 5,
    "sweeper": 6,
    "full_back": 7,
    "wing_back": 8,
    "inverted_wing_back": 9,
    "no_nonsense_full_back": 10,
    "complete_wing_back": 11,
    "defensive_midfielder": 12,
    "anchor_man": 13,
    "ball_winning_midfielder": 14,
    "deep_lying_playmaker": 15,
    "half_back": 16,
    "regista": 17,
    "roaming_playmaker": 18,
    "segundo_volante": 19,
    "central_midfielder": 20,
    "box_to_box_midfielder": 21,
    "carrilero": 22,
    "mezzala": 23,
    "wide_midfielder": 24,
    "inverted_winger": 25,
    "wide_playmaker": 26,
    "attacking_midfielder": 27,
    "shadow_striker": 28,
    "advanced_playmaker": 29,
    "trequartista": 30,
    "enganche": 31,
    "raumdeuter": 32,
    "winger": 33,
    "inside_forward": 34,
    "defensive_winger": 35,
    "advanced_forward": 36,
    "deep_lying_forward": 37,
    "target_forward": 38,
    "poacher": 39,
    "pressing_forward": 40,
    "false_nine": 41
}

# Ejecutar para todos los roles
with get_db_cursor() as (cursor, _):
    for role, role_id in ROLE_IDS.items():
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
            LIMIT 5000;
        """

        cursor.execute(query)
        rows = cursor.fetchall()

        scores = []
        for row in rows:
            stats = {key: row[key] for key in row.keys()}
            score = calculate_playmaking(stats, role)
            scores.append(score)

        if scores:
            plt.figure(figsize=(10, 6))
            plt.hist(scores, bins=20, edgecolor='black', color='skyblue')
            plt.title(f"Playmaking Score Distribution for Role: {role}")
            plt.xlabel("Playmaking Score")
            plt.ylabel("Number of Players")
            plt.grid(True, linestyle='--', alpha=0.7)
            plt.tight_layout()
            plt.savefig(os.path.join(output_dir, f"{role}_distribution.png"))
            plt.close()
