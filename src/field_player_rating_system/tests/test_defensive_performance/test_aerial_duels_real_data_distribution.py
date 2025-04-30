import matplotlib.pyplot as plt
from field_player_rating_system.data.db_connection import get_db_cursor
from field_player_rating_system.calculator.defensive_performance import calculate_aerial_duels

ROLE = "central_defender"

def test_aerial_duels_real_data_distribution():
    query = """
        SELECT 
            sm.aerials_won,
            sm.aerials_lost,
            pm1.metric_value AS normalized_aerial_dominance,
            pm2.metric_value AS normalized_team_difficulty_index,
            pm3.metric_value AS match_intensity
        FROM stats_miscellaneous sm
        JOIN stats s ON s.stats_id = sm.stats_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN position_roles pr ON pr.position_id = ppim.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'normalized_aerial_dominance'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'normalized_team_difficulty_index'
        LEFT JOIN player_metrics pm3 ON pm3.player_id = s.player_id AND pm3.match_id = s.match_id AND pm3.metric_name = 'match_intensity'
        WHERE pr.role_id = 3
        AND (sm.aerials_won IS NOT NULL OR sm.aerials_lost IS NOT NULL)
        LIMIT 5000;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        rows = cursor.fetchall()

    scores = []
    for row in rows:
        stats = {
            "aerials_won": row["aerials_won"] or 0,
            "aerials_lost": row["aerials_lost"] or 0,
            "normalized_aerial_dominance": row["normalized_aerial_dominance"] or 0.5,
            "normalized_team_difficulty_index": row["normalized_team_difficulty_index"] or 0.5,
            "match_intensity": row["match_intensity"] or 1.0,
        }
        score = calculate_aerial_duels(stats, ROLE)
        scores.append(score)

    # Plot histogram
    plt.figure(figsize=(10, 6))
    plt.hist(scores, bins=20, edgecolor="black", color="skyblue")
    plt.title("Aerial Duels Score Distribution (Real DB Data)")
    plt.xlabel("Aerial Duels Score")
    plt.ylabel("Number of Players")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.show()
