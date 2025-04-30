from field_player_rating_system.data.db_connection import get_db_cursor

def test_ground_duels_debug_factors():
    query = """
        SELECT 
            p.first_name,
            p.last_name,
            pos.name AS position_name,
            sda.challenge_won,
            sda.challenges_lost,
            pm1.metric_value AS normalized_team_defensive_activity,
            pm2.metric_value AS match_intensity,
            pm3.metric_value AS normalized_defensive_dependency
        FROM stats_defensive_actions sda
        JOIN stats s ON s.stats_id = sda.stats_id
        JOIN players p ON p.player_id = s.player_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN positions pos ON pos.position_id = ppim.position_id
        JOIN position_roles pr ON pr.position_id = pos.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'normalized_team_defensive_activity'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'match_intensity'
        LEFT JOIN player_metrics pm3 ON pm3.player_id = s.player_id AND pm3.match_id = s.match_id AND pm3.metric_name = 'normalized_defensive_dependency'
        WHERE pr.role_id = 3
        AND (sda.challenge_won IS NOT NULL OR sda.challenges_lost IS NOT NULL)
        LIMIT 300;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        rows = cursor.fetchall()

        for row in rows:
            stats = {
                "challenges_won": row["challenge_won"] or 0,
                "challenges_lost": row["challenges_lost"] or 0,
                "normalized_team_defensive_activity": row["normalized_team_defensive_activity"] or 0.5,
                "match_intensity": row["match_intensity"] or 1.0,
                "normalized_defensive_dependency": row["normalized_defensive_dependency"] or 0.5,
            }

            from field_player_rating_system.calculator.defensive_performance import calculate_ground_duels
            score = calculate_ground_duels(stats, "central_defender")

            print(f"\nPlayer: {row['first_name']} {row['last_name']} - Position: {row['position_name']}")
            print(f"  Ground Duels Won: {stats['challenges_won']}, Ground Duels Lost: {stats['challenges_lost']}")
            print(f"  Team Defensive Activity: {stats['normalized_team_defensive_activity']:.2f}, "
                  f"Match Intensity: {stats['match_intensity']:.2f}, "
                  f"Defensive Dependency: {stats['normalized_defensive_dependency']:.2f}")
            print(f"  ➤ Final Ground Duels Score: {score:.4f}")
