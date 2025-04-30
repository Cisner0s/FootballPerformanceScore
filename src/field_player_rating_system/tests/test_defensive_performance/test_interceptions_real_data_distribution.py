import matplotlib.pyplot as plt
from field_player_rating_system.calculator.defensive_performance import calculate_interceptions
from field_player_rating_system.data.db_connection import get_db_cursor

ROLE = "central_defender"

def test_interceptions_real_data_distribution():
    query = """
        SELECT 
            sda.interceptions,
            pm1.metric_value AS normalized_defensive_reading,
            pm2.metric_value AS normalized_team_defensive_activity,
            pm3.metric_value AS normalized_team_difficulty_index,
            pm4.metric_value AS normalized_defensive_dependency
        FROM stats_defensive_actions sda
        JOIN stats s ON s.stats_id = sda.stats_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN position_roles pr ON pr.position_id = ppim.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'normalized_defensive_reading'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'normalized_team_defensive_activity'
        LEFT JOIN player_metrics pm3 ON pm3.player_id = s.player_id AND pm3.match_id = s.match_id AND pm3.metric_name = 'normalized_team_difficulty_index'
        LEFT JOIN player_metrics pm4 ON pm4.player_id = s.player_id AND pm4.match_id = s.match_id AND pm4.metric_name = 'normalized_defensive_dependency'
        WHERE pr.role_id = 3
        AND sda.interceptions IS NOT NULL
        LIMIT 1000;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        scores = []
        for row in cursor.fetchall():
            stats = {
                "interceptions": row["interceptions"] or 0,
                "normalized_defensive_reading": row["normalized_defensive_reading"] or 0.5,
                "normalized_team_defensive_activity": row["normalized_team_defensive_activity"] or 0.5,
                "normalized_team_difficulty_index": row["normalized_team_difficulty_index"] or 0.5,
                "normalized_defensive_dependency": row["normalized_defensive_dependency"] or 0.5,
            }
            score = calculate_interceptions(stats, ROLE)
            scores.append(score)

    plt.figure(figsize=(10, 6))
    plt.hist(scores, bins=20, color='lightgreen', edgecolor='black')
    plt.title("Interceptions Score Distribution (Real DB Data)")
    plt.xlabel("Interceptions Score")
    plt.ylabel("Number of Players")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.show()
