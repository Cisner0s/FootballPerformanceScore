from field_player_rating_system.calculator.reliability import calculate_reliability
from field_player_rating_system.data.db_connection import get_db_cursor

ROLE = "central_defender"

def test_reliability_debug_factors():
    query = """
        SELECT 
            p.first_name,
            p.last_name,
            pos.name AS position_name,
            sda.errors,
            sda.challenges AS defensive_duels_total,
            sda.challenge_won AS defensive_duels_won,
            sda.interceptions,
            pm1.metric_value AS max_negative_events,
            pm2.metric_value AS max_recoveries
        FROM stats_defensive_actions sda
        JOIN stats s ON s.stats_id = sda.stats_id
        JOIN players p ON p.player_id = s.player_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN positions pos ON pos.position_id = ppim.position_id
        JOIN position_roles pr ON pr.position_id = pos.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'max_negative_events'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'max_recoveries'
        WHERE pr.role_id = 3
        LIMIT 50;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        rows = cursor.fetchall()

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

            print(f"\nPlayer: {row['first_name']} {row['last_name']} - Position: {row['position_name']}")
            print(f"  Errors: {stats['errors']}, Duels Lost: {max(0, stats['defensive_duels_total'] - stats['defensive_duels_won'])}")
            print(f"  Interceptions: {stats['interceptions']}")
            print(f"  Max Negative Events: {stats['max_negative_events']}, Max Recoveries: {stats['max_recoveries']}")
            print(f"  ➤ Final Reliability Score: {score:.4f}")
