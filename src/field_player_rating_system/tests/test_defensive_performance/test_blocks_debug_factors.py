from field_player_rating_system.calculator.defensive_performance import calculate_blocks
from field_player_rating_system.data.db_connection import get_db_cursor

ROLE = "central_defender"

def test_blocks_debug_factors():
    query = """
        SELECT 
            p.first_name,
            p.last_name,
            pos.name AS position_name,
            sda.blocked_shots,
            sda.blocked_passes,
            pm1.metric_value AS match_pressure,
            pm2.metric_value AS normalized_team_defensive_activity,
            pm3.metric_value AS normalized_avg_shots_conceded
        FROM stats_defensive_actions sda
        JOIN stats s ON s.stats_id = sda.stats_id
        JOIN players p ON p.player_id = s.player_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN positions pos ON pos.position_id = ppim.position_id
        JOIN position_roles pr ON pr.position_id = pos.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'match_pressure'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'normalized_team_defensive_activity'
        LEFT JOIN player_metrics pm3 ON pm3.player_id = s.player_id AND pm3.match_id = s.match_id AND pm3.metric_name = 'normalized_avg_shots_conceded'
        WHERE pr.role_id = 3
        AND (sda.blocked_shots IS NOT NULL OR sda.blocked_passes IS NOT NULL)
        LIMIT 50;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        rows = cursor.fetchall()

        for row in rows:
            stats = {
                "blocked_shots": row["blocked_shots"] or 0,
                "blocked_passes": row["blocked_passes"] or 0,
                "match_pressure": row["match_pressure"] or 1.0,
                "normalized_team_defensive_activity": row["normalized_team_defensive_activity"] or 0.5,
                "normalized_avg_shots_conceded": row["normalized_avg_shots_conceded"] or 0.5,
            }

            score = calculate_blocks(stats, ROLE)

            print(f"\nPlayer: {row['first_name']} {row['last_name']} - Position: {row['position_name']}")
            print(f"  Blocked Shots: {stats['blocked_shots']}, Blocked Passes: {stats['blocked_passes']}")
            print(f"  Match Pressure: {stats['match_pressure']:.2f}, "
                  f"Team Def Activity: {stats['normalized_team_defensive_activity']:.2f}, "
                  f"Avg Shots Conceded: {stats['normalized_avg_shots_conceded']:.2f}")
            print(f"  ➤ Final Blocks Score: {score:.4f}")
