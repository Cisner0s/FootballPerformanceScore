import matplotlib.pyplot as plt
from field_player_rating_system.calculator.defensive_performance import calculate_tackling
from field_player_rating_system.data.db_connection import get_db_cursor

ROLE = "central_defender"

def fetch_real_tackling_data(limit=500):
    query = """
        SELECT 
            sda.tackles,
            sda.tackles_won,
            sda.tackles_def_3rd,
            sda.tackles_mid_3rd,
            sda.tackles_att_3rd,
            pm1.metric_value AS normalized_team_defensive_activity,
            pm2.metric_value AS normalized_team_difficulty_index,
            mm.metric_value AS match_intensity,
            p.first_name,
            p.last_name,
            pos.name AS position_name
        FROM stats_defensive_actions sda
        JOIN stats s ON s.stats_id = sda.stats_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN position_roles pr ON pr.position_id = ppim.position_id
        JOIN players p ON p.player_id = s.player_id
        JOIN positions pos ON pos.position_id = ppim.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'normalized_team_defensive_activity'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'normalized_team_difficulty_index'
        LEFT JOIN match_metrics mm ON mm.match_id = s.match_id AND mm.metric_name = 'match_intensity'
        WHERE pr.role_id = 3
        AND sda.tackles IS NOT NULL
        LIMIT %s;
    """

    stats_list = []
    with get_db_cursor() as (cursor, _):
        cursor.execute(query, (limit,))
        for row in cursor.fetchall():
            stats = {
                "tackles": row["tackles"] or 0,
                "tackles_won": row["tackles_won"] or 0,
                "tackles_def_3rd": row["tackles_def_3rd"] or 0,
                "tackles_mid_3rd": row["tackles_mid_3rd"] or 0,
                "tackles_att_3rd": row["tackles_att_3rd"] or 0,
                "normalized_team_defensive_activity": row["normalized_team_defensive_activity"] or 0.5,
                "normalized_team_difficulty_index": row["normalized_team_difficulty_index"] or 0.5,
                "match_intensity": row["match_intensity"] or 1.0
            }
            stats_list.append(stats)
            print(f"Selected Player: {row['first_name']} {row['last_name']} - Position: {row['position_name']}")

    return stats_list

def test_tackling_real_data_distribution():
    data = fetch_real_tackling_data(limit=10000)
    scores = [calculate_tackling(stats, ROLE) for stats in data]

    plt.figure(figsize=(10, 6))
    plt.hist(scores, bins=20, color='skyblue', edgecolor='black')
    plt.title("Tackling Score Distribution (Real DB Data)")
    plt.xlabel("Tackling Score")
    plt.ylabel("Number of Players")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.show()
