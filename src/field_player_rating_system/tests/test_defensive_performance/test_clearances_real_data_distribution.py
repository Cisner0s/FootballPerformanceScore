import matplotlib.pyplot as plt
from field_player_rating_system.calculator.defensive_performance import calculate_clearances
from field_player_rating_system.data.db_connection import get_db_cursor

ROLE = "central_defender"

def fetch_clearances_scores_from_db(limit=500):
    query = """
        SELECT 
            sda.clearances,
            pm1.metric_value AS normalized_team_defensive_activity,
            pm2.metric_value AS normalized_team_difficulty_index,
            mm.metric_value AS match_intensity,
            tm.metric_value AS team_defensive_activity
        FROM stats_defensive_actions sda
        JOIN stats s ON s.stats_id = sda.stats_id
        JOIN players p ON p.player_id = s.player_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN positions pos ON pos.position_id = ppim.position_id
        JOIN position_roles pr ON pr.position_id = pos.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'normalized_team_defensive_activity'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'normalized_team_difficulty_index'
        LEFT JOIN match_metrics mm ON mm.match_id = s.match_id AND mm.metric_name = 'match_intensity'
        LEFT JOIN team_metrics tm ON tm.team_id = p.team_id AND tm.league_id IS NOT NULL AND tm.metric_name = 'team_defensive_activity'
        WHERE pr.role_id = 3
        AND sda.clearances IS NOT NULL
        LIMIT %s;
    """

    scores = []
    with get_db_cursor() as (cursor, _):
        cursor.execute(query, (limit,))
        rows = cursor.fetchall()
        for row in rows:
            stats = {
                "clearances": row["clearances"] or 0,
                "normalized_team_defensive_activity": row["normalized_team_defensive_activity"] or 0.5,
                "normalized_team_difficulty_index": row["normalized_team_difficulty_index"] or 0.5,
                "match_intensity": row["match_intensity"] or 1.0,
                "team_defensive_activity": row["team_defensive_activity"] or 0.5,
            }
            score = calculate_clearances(stats, ROLE)
            scores.append(score)
    return scores

def test_clearances_real_data_distribution():
    scores = fetch_clearances_scores_from_db(limit=5000)

    plt.figure(figsize=(10, 6))
    plt.hist(scores, bins=20, color='skyblue', edgecolor='black')
    plt.title("Clearances Score Distribution (Real DB Data)")
    plt.xlabel("Clearances Score")
    plt.ylabel("Number of Players")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.show()
