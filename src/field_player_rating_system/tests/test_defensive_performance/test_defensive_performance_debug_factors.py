from field_player_rating_system.data.db_connection import get_db_cursor
from field_player_rating_system.calculator.defensive_performance import calculate_defensive_performance

ROLE = "central_defender"

def test_defensive_performance_debug_factors():
    query = """
        SELECT 
            p.first_name,
            p.last_name,
            pos.name AS position_name,
            sda.tackles,
            sda.tackles_won,
            sda.tackles_def_3rd,
            sda.tackles_mid_3rd,
            sda.tackles_att_3rd,
            sda.interceptions,
            sda.blocked_shots,
            sda.blocked_passes,
            sda.clearances,
            sm.aerials_won,
            sm.aerials_lost,
            sda.challenge_won,
            sda.challenges_lost,
            pm1.metric_value AS normalized_team_defensive_activity,
            pm2.metric_value AS normalized_team_difficulty_index,
            pm3.metric_value AS match_intensity,
            pm4.metric_value AS team_defensive_activity,
            pm5.metric_value AS normalized_defensive_reading,
            pm6.metric_value AS match_pressure,
            pm7.metric_value AS normalized_avg_shots_conceded,
            pm8.metric_value AS normalized_defensive_dependency,
            pm9.metric_value AS normalized_aerial_dominance
        FROM stats_defensive_actions sda
        JOIN stats s ON s.stats_id = sda.stats_id
        JOIN stats_miscellaneous sm ON sm.stats_id = s.stats_id
        JOIN players p ON p.player_id = s.player_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN positions pos ON pos.position_id = ppim.position_id
        JOIN position_roles pr ON pr.position_id = pos.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'normalized_team_defensive_activity'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'normalized_team_difficulty_index'
        LEFT JOIN player_metrics pm3 ON pm3.player_id = s.player_id AND pm3.match_id = s.match_id AND pm3.metric_name = 'match_intensity'
        LEFT JOIN player_metrics pm4 ON pm4.player_id = s.player_id AND pm4.match_id = s.match_id AND pm4.metric_name = 'team_defensive_activity'
        LEFT JOIN player_metrics pm5 ON pm5.player_id = s.player_id AND pm5.match_id = s.match_id AND pm5.metric_name = 'normalized_defensive_reading'
        LEFT JOIN player_metrics pm6 ON pm6.player_id = s.player_id AND pm6.match_id = s.match_id AND pm6.metric_name = 'match_pressure'
        LEFT JOIN player_metrics pm7 ON pm7.player_id = s.player_id AND pm7.match_id = s.match_id AND pm7.metric_name = 'normalized_avg_shots_conceded'
        LEFT JOIN player_metrics pm8 ON pm8.player_id = s.player_id AND pm8.match_id = s.match_id AND pm8.metric_name = 'normalized_defensive_dependency'
        LEFT JOIN player_metrics pm9 ON pm9.player_id = s.player_id AND pm9.match_id = s.match_id AND pm9.metric_name = 'normalized_aerial_dominance'
        WHERE pr.role_id = 3
        LIMIT 300;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        rows = cursor.fetchall()

        for row in rows:
            stats = {
                "tackles": row["tackles"] or 0,
                "tackles_won": row["tackles_won"] or 0,
                "tackles_def_3rd": row["tackles_def_3rd"] or 0,
                "tackles_mid_3rd": row["tackles_mid_3rd"] or 0,
                "tackles_att_3rd": row["tackles_att_3rd"] or 0,
                "interceptions": row["interceptions"] or 0,
                "blocked_shots": row["blocked_shots"] or 0,
                "blocked_passes": row["blocked_passes"] or 0,
                "clearances": row["clearances"] or 0,
                "aerials_won": row["aerials_won"] or 0,
                "aerials_lost": row["aerials_lost"] or 0,
                "challenge_won": row["challenge_won"] or 0,
                "challenges_lost": row["challenges_lost"] or 0,
                "normalized_team_defensive_activity": row["normalized_team_defensive_activity"] or 0.5,
                "normalized_team_difficulty_index": row["normalized_team_difficulty_index"] or 1.0,
                "match_intensity": row["match_intensity"] or 1.0,
                "team_defensive_activity": row["team_defensive_activity"] or 0.5,
                "normalized_defensive_reading": row["normalized_defensive_reading"] or 0.5,
                "match_pressure": row["match_pressure"] or 1.0,
                "normalized_avg_shots_conceded": row["normalized_avg_shots_conceded"] or 0.5,
                "normalized_defensive_dependency": row["normalized_defensive_dependency"] or 0.5,
                "normalized_aerial_dominance": row["normalized_aerial_dominance"] or 0.5,
            }

            score = calculate_defensive_performance(stats, ROLE)

            print(f"\nPlayer: {row['first_name']} {row['last_name']} - Position: {row['position_name']}")
            print(f"  Tackles: {stats['tackles']}, Tackles Won: {stats['tackles_won']}, D3rd: {stats['tackles_def_3rd']}, M3rd: {stats['tackles_mid_3rd']}, A3rd: {stats['tackles_att_3rd']}")
            print(f"  Interceptions: {stats['interceptions']}, Blocked Shots: {stats['blocked_shots']}, Blocked Passes: {stats['blocked_passes']}, Clearances: {stats['clearances']}")
            print(f"  Aerials Won: {stats['aerials_won']}, Aerials Lost: {stats['aerials_lost']}")
            print(f"  Challenges Won: {stats['challenge_won']}, Challenges Lost: {stats['challenges_lost']}")
            print(f"  Team Def Activity: {stats['normalized_team_defensive_activity']}, Difficulty: {stats['normalized_team_difficulty_index']}, Intensity: {stats['match_intensity']}")
            print(f"  Dependency: {stats['normalized_defensive_dependency']}, Aerial Dom: {stats['normalized_aerial_dominance']}, Pressure: {stats['match_pressure']}, Shots Conceded: {stats['normalized_avg_shots_conceded']}")
            print(f"  Defensive Reading: {stats['normalized_defensive_reading']}, Raw Team Activity: {stats['team_defensive_activity']}")
            print(f"  \u27a4 Final Defensive Performance Score: {score:.4f}")
