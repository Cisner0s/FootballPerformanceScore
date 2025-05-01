import os
import matplotlib.pyplot as plt
from field_player_rating_system.data.db_connection import get_db_cursor
from field_player_rating_system.calculator.dribbling_and_carrying import calculate_dribbling_and_carrying

output_dir = "dribbling_distributions"
os.makedirs(output_dir, exist_ok=True)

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

with get_db_cursor() as (cursor, _):
    for role, role_id in ROLE_IDS.items():
        query = f"""
            SELECT
                sp.take_ons_attempted,
                sp.take_ons_successful,
                sp.take_ons_successful_pct,
                sp.take_ons_tackled,
                sp.take_ons_tackled_pct,
                sp.carries,
                sp.carries_progressive_distance,
                sp.progressive_carries,
                sp.carries_into_final_third,
                sp.carries_into_penalty_area,
                sp.miscontrols,
                sp.dispossessed,
                sp.passes_received,
                sp.progressive_passes_received,
                pm1.metric_value AS offensive_dependency,
                pm2.metric_value AS normalized_team_offensive_efficiency,
                pm3.metric_value AS normalized_possession_efficiency,
                pm4.metric_value AS normalized_final_third_activity,
                pm5.metric_value AS normalized_combined_dependency
            FROM stats_possession sp
            JOIN stats s ON s.stats_id = sp.stats_id
            JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
            JOIN position_roles pr ON pr.position_id = ppim.position_id
            LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'offensive_dependency'
            LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'normalized_team_offensive_efficiency'
            LEFT JOIN player_metrics pm3 ON pm3.player_id = s.player_id AND pm3.match_id = s.match_id AND pm3.metric_name = 'normalized_possession_efficiency'
            LEFT JOIN player_metrics pm4 ON pm4.player_id = s.player_id AND pm4.match_id = s.match_id AND pm4.metric_name = 'normalized_final_third_activity'
            LEFT JOIN player_metrics pm5 ON pm5.player_id = s.player_id AND pm5.match_id = s.match_id AND pm5.metric_name = 'normalized_combined_dependency'
            WHERE pr.role_id = {role_id}
            LIMIT 5000;
        """

        cursor.execute(query)
        rows = cursor.fetchall()

        scores = []
        for row in rows:
            stats = {key: row[key] for key in row.keys()}
            score = calculate_dribbling_and_carrying(stats, role)
            scores.append(score)

        if scores:
            plt.figure(figsize=(10, 6))
            plt.hist(scores, bins=20, edgecolor='black', color='mediumseagreen')
            plt.title(f"Dribbling & Carrying Score Distribution for Role: {role}")
            plt.xlabel("Score")
            plt.ylabel("Number of Players")
            plt.grid(True, linestyle='--', alpha=0.7)
            plt.tight_layout()
            plt.savefig(os.path.join(output_dir, f"{role}_distribution.png"))
            plt.close()
