from field_player_rating_system.data.db_connection import get_db_cursor
from field_player_rating_system.calculator.offensive_contribution import calculate_offensive_contribution

ROLE = "attacking_midfielder"

def test_offensive_contribution_debug_factors():
    query = """
        SELECT 
            p.first_name,
            p.last_name,
            pos.name AS position_name,
            s.goals,
            s.assists,
            ss.shots,
            ss.shots_on_target,
            ss.xG,
            ss.shot_creating_actions,
            ss.goal_creating_actions,
            pm1.metric_value AS normalized_team_offensive_efficiency,
            pm2.metric_value AS normalized_team_effective_shot_ratio,
            pm3.metric_value AS normalized_team_avg_assists,
            pm4.metric_value AS normalized_avg_shots_conceded
        FROM stats s
        JOIN players p ON p.player_id = s.player_id
        JOIN stats_summary ss ON ss.stats_id = s.stats_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN positions pos ON pos.position_id = ppim.position_id
        JOIN position_roles pr ON pr.position_id = pos.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'normalized_team_offensive_efficiency'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'normalized_team_effective_shot_ratio'
        LEFT JOIN player_metrics pm3 ON pm3.player_id = s.player_id AND pm3.match_id = s.match_id AND pm3.metric_name = 'normalized_team_avg_assists'
        LEFT JOIN player_metrics pm4 ON pm4.player_id = s.player_id AND pm4.match_id = s.match_id AND pm4.metric_name = 'normalized_avg_shots_conceded'
        WHERE pr.role_id = 27
        LIMIT 50;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        rows = cursor.fetchall()

        for row in rows:
            stats = {
                "goals": row["goals"] or 0,
                "assists": row["assists"] or 0,
                "shots": row["shots"] or 0,
                "shots_on_target": row["shots_on_target"] or 0,
                "xG": row["xG"] or 0.1,
                "shot_creating_actions": row["shot_creating_actions"] or 0,
                "goal_creating_actions": row["goal_creating_actions"] or 0,
                "normalized_team_offensive_efficiency": row["normalized_team_offensive_efficiency"] or 0.5,
                "normalized_team_effective_shot_ratio": row["normalized_team_effective_shot_ratio"] or 0.5,
                "normalized_team_avg_assists": row["normalized_team_avg_assists"] or 0.5,
                "normalized_avg_shots_conceded": row["normalized_avg_shots_conceded"] or 0.5
            }

            score = calculate_offensive_contribution(stats, ROLE)

            print(f"\nPlayer: {row['first_name']} {row['last_name']} - Position: {row['position_name']}")
            print(f"  Goals: {stats['goals']}, Assists: {stats['assists']}")
            print(f"  Shots: {stats['shots']}, On Target: {stats['shots_on_target']}, xG: {stats['xG']}")
            print(f"  SCA: {stats['shot_creating_actions']}, GCA: {stats['goal_creating_actions']}")
            print(f"  Team Eff.: {stats['normalized_team_offensive_efficiency']}, "
                  f"Shot Ratio: {stats['normalized_team_effective_shot_ratio']}, "
                  f"Avg Assists: {stats['normalized_team_avg_assists']}, "
                  f"Avg Shots Conceded: {stats['normalized_avg_shots_conceded']}")
            print(f"  ➤ Final Offensive Contribution Score: {score:.4f}")
