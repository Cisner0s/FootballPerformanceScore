from field_player_rating_system.calculator.defensive_performance import calculate_interceptions
from field_player_rating_system.data.db_connection import get_db_cursor

ROLE = "central_defender"

def test_interceptions_debug_factors():
    query = """
        SELECT 
            sm.stats_id,
            p.first_name,
            p.last_name,
            pos.name AS position_name,
            sda.interceptions,
            pm1.metric_value AS normalized_defensive_reading,
            pm2.metric_value AS normalized_team_defensive_activity,
            pm3.metric_value AS normalized_team_difficulty_index,
            pm4.metric_value AS normalized_defensive_dependency
        FROM stats_defensive_actions sda
        JOIN stats sm ON sm.stats_id = sda.stats_id
        JOIN players p ON p.player_id = sm.player_id
        JOIN player_positions_in_match ppim ON ppim.player_id = sm.player_id AND ppim.match_id = sm.match_id
        JOIN positions pos ON pos.position_id = ppim.position_id
        JOIN position_roles pr ON pr.position_id = pos.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = sm.player_id AND pm1.match_id = sm.match_id AND pm1.metric_name = 'normalized_defensive_reading'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = sm.player_id AND pm2.match_id = sm.match_id AND pm2.metric_name = 'normalized_team_defensive_activity'
        LEFT JOIN player_metrics pm3 ON pm3.player_id = sm.player_id AND pm3.match_id = sm.match_id AND pm3.metric_name = 'normalized_team_difficulty_index'
        LEFT JOIN player_metrics pm4 ON pm4.player_id = sm.player_id AND pm4.match_id = sm.match_id AND pm4.metric_name = 'normalized_defensive_dependency'
        WHERE pr.role_id = 3
        AND sda.interceptions IS NOT NULL
        LIMIT 50;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        for row in cursor.fetchall():
            interceptions = row["interceptions"] or 0
            reading = row["normalized_defensive_reading"] or 0.5
            def_activity = row["normalized_team_defensive_activity"] or 0.5
            difficulty = row["normalized_team_difficulty_index"] or 0.5
            dependency = row["normalized_defensive_dependency"] or 0.5

            base_score = min(interceptions / 6, 1)
            context_factor = (reading + def_activity + (1 - difficulty) + dependency) / 4
            context_factor = min(max(context_factor, 0.5), 1.5)

            final_score = calculate_interceptions({
                "interceptions": interceptions,
                "normalized_defensive_reading": reading,
                "normalized_team_defensive_activity": def_activity,
                "normalized_team_difficulty_index": difficulty,
                "normalized_defensive_dependency": dependency
            }, ROLE)

            print(f"\nPlayer: {row['first_name']} {row['last_name']} - Position: {row['position_name']}")
            print(f"  Interceptions: {interceptions}")
            print(f"  Base Score: {base_score:.2f}")
            print(f"  Context Factor: {context_factor:.2f}")
            print(f"  ➤ Final Interceptions Score: {final_score:.4f}")
