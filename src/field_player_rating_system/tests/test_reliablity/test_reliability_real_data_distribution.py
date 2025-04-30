import matplotlib.pyplot as plt
from field_player_rating_system.data.db_connection import get_db_cursor
from field_player_rating_system.calculator.reliability import calculate_reliability

ROLE = "central_defender"

def test_reliability_real_data_distribution():
    query = """
        SELECT 
            sda.errors,
            sda.challenges AS defensive_duels_total,
            sda.challenge_won AS defensive_duels_won,
            sda.interceptions,
            pm1.metric_value AS max_negative_events,
            pm2.metric_value AS max_recoveries
        FROM stats_defensive_actions sda
        JOIN stats s ON s.stats_id = sda.stats_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN position_roles pr ON pr.position_id = ppim.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'max_negative_events'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'max_recoveries'
        WHERE pr.role_id = 3 
        LIMIT 5000;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        rows = cursor.fetchall()

    scores = []
    for row in rows:
        stats = {
            "errors": row["errors"] or 0,
            "defensive_duels_total": row["defensive_duels_total"] or 0,
            "defensive_duels_won": row["defensive_duels_won"] or 0,
            "interceptions": row["interceptions"] or 0,
            "max_negative_events": row["max_negative_events"] or 10,
            "max_recoveries": row["max_recoveries"] or 15,
        }
        score = calculate_reliability(stats, ROLE)
        scores.append(score)

    plt.figure(figsize=(10, 6))
    plt.hist(scores, bins=20, edgecolor="black", color="skyblue")
    plt.title("Reliability Score Distribution (Real DB Data)")
    plt.xlabel("Reliability Score")
    plt.ylabel("Number of Players")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.show()
