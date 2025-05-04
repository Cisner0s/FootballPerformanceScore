from field_player_rating_system.data.db_connection import get_db_cursor
from field_player_rating_system.utils.log_config import setup_logger

logger = setup_logger('fp_data_fetcher', 'fp_data_fetcher.log')

def execute_query(query, params=None, fetch_one=False):
    try:
        with get_db_cursor() as (cursor, _):
            cursor.execute(query, params or ())
            return cursor.fetchone() if fetch_one else cursor.fetchall()
    except Exception as e:
        logger.error(f"❌ Error executing query: {query} | Params: {params} | Error: {e}")
        raise

def fetch_all_matches():
    logger.info("Fetching all match IDs from 'stats' table...")
    query = "SELECT DISTINCT match_id FROM stats"
    matches = execute_query(query)
    match_ids = [row["match_id"] for row in matches]
    logger.info(f"Fetched {len(match_ids)} match IDs.")
    return match_ids

def fetch_field_players_for_match(match_id):
    logger.info(f"Fetching field players for match {match_id}...")
    query = """
    SELECT DISTINCT s.player_id
    FROM stats s
    JOIN player_positions_in_match ppm ON ppm.player_id = s.player_id AND ppm.match_id = s.match_id
    JOIN positions pos ON pos.position_id = ppm.position_id
    WHERE pos.abbreviation != 'GK' AND s.match_id = %s
    """
    players = execute_query(query, (match_id,))
    logger.info(f"Found {len(players)} field players for match {match_id}.")
    return players

def fetch_field_player_stats(player_id, match_id):
    logger.info(f"Fetching stats for player {player_id} in match {match_id}...")

    query = """
       SELECT 
        -- Defensive performance
        sda.tackles, sda.tackles_won, sda.tackles_def_3rd, sda.tackles_mid_3rd, sda.tackles_att_3rd,
        sda.interceptions, sda.blocked_shots, sda.blocked_passes, sda.clearances,
        sm.aerials_won, sm.aerials_lost, sda.challenge_won, sda.challenges_lost,

        -- Reliability
        sda.errors, sda.challenges AS defensive_duels_total, sda.challenge_won AS defensive_duels_won,

        -- Discipline
        s.yellow_cards, s.red_cards, sm.fouls_committed,

        -- Offensive contribution
        s.goals, s.assists, ss.shots_on_target, ss.shots, ss.xG,
        ss.shot_creating_actions, ss.goal_creating_actions,

        -- Playmaking
        sp.pass_completion_pct, sp.passes_completed, sp.passes_attempted,
        sp.pass_completion_pct_medium, sp.pass_completion_pct_long,
        sp.passes_completed_medium, sp.passes_completed_long,
        sp.passes_into_final_third, sp.progressive_passes, sp.passes_progressive_distance,
        sp.key_passes, sp.expected_assists,
        spt.passes_switches, spt.passes_blocked, spt.through_balls,

        -- Dribbling and carrying
        spo.take_ons_attempted, spo.take_ons_successful, spo.take_ons_tackled,
        spo.carries, spo.carries_progressive_distance, spo.progressive_carries,
        spo.carries_into_final_third, spo.carries_into_penalty_area,
        spo.miscontrols, spo.dispossessed, spo.passes_received, spo.progressive_passes_received,

        -- Match metrics
        mm1.metric_value AS match_intensity,
        mm2.metric_value AS match_pressure,

        -- Team metrics
        tm1.metric_value AS normalized_team_offensive_efficiency,
        tm2.metric_value AS normalized_team_defensive_activity,
        tm3.metric_value AS normalized_avg_shots_conceded,
        tm4.metric_value AS normalized_team_avg_assists,
        tm5.metric_value AS normalized_team_effective_shot_ratio,
        tm6.metric_value AS normalized_team_avg_progressive_passes,
        tm7.metric_value AS normalized_possession_efficiency,
        tm8.metric_value AS normalized_team_difficulty_index,
        tm9.metric_value AS team_defensive_activity,
        tm10.metric_value AS normalized_avg_possession,

        -- Player metrics
        pm2.metric_value AS normalized_defensive_reading,
        pm3.metric_value AS normalized_defensive_dependency,
        pm4.metric_value AS normalized_aerial_dominance,
        pm5.metric_value AS offensive_dependency,
        pm7.metric_value AS normalized_final_third_activity,
        pm8.metric_value AS normalized_combined_dependency

        FROM stats s
        JOIN players p ON s.player_id = p.player_id
        JOIN teams t ON p.team_id = t.team_id
        JOIN stats_defensive_actions sda ON sda.stats_id = s.stats_id
        JOIN stats_miscellaneous sm ON sm.stats_id = s.stats_id
        JOIN stats_summary ss ON ss.stats_id = s.stats_id
        JOIN stats_passing sp ON sp.stats_id = s.stats_id
        JOIN stats_pass_types spt ON spt.stats_id = s.stats_id
        JOIN stats_possession spo ON spo.stats_id = s.stats_id

        -- Match metrics
        LEFT JOIN match_metrics mm1 ON mm1.match_id = s.match_id AND mm1.metric_name = 'match_intensity'
        LEFT JOIN match_metrics mm2 ON mm2.match_id = s.match_id AND mm2.metric_name = 'match_pressure'

        -- Team metrics
        LEFT JOIN team_metrics tm1 ON tm1.team_id = t.team_id AND tm1.metric_name = 'normalized_team_offensive_efficiency'
        LEFT JOIN team_metrics tm2 ON tm2.team_id = t.team_id AND tm2.metric_name = 'normalized_team_defensive_activity'
        LEFT JOIN team_metrics tm3 ON tm3.team_id = t.team_id AND tm3.metric_name = 'normalized_avg_shots_conceded'
        LEFT JOIN team_metrics tm4 ON tm4.team_id = t.team_id AND tm4.metric_name = 'normalized_team_avg_assists'
        LEFT JOIN team_metrics tm5 ON tm5.team_id = t.team_id AND tm5.metric_name = 'normalized_team_effective_shot_ratio'
        LEFT JOIN team_metrics tm6 ON tm6.team_id = t.team_id AND tm6.metric_name = 'normalized_team_avg_progressive_passes'
        LEFT JOIN team_metrics tm7 ON tm7.team_id = t.team_id AND tm7.metric_name = 'normalized_possession_efficiency'
        LEFT JOIN team_metrics tm8 ON tm8.team_id = t.team_id AND tm8.metric_name = 'normalized_team_difficulty_index'
        LEFT JOIN team_metrics tm9 ON tm9.team_id = t.team_id AND tm9.metric_name = 'team_defensive_activity'
        LEFT JOIN team_metrics tm10 ON tm10.team_id = t.team_id AND tm10.metric_name = 'normalized_avg_possession'

        -- Player metrics
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'normalized_defensive_reading'
        LEFT JOIN player_metrics pm3 ON pm3.player_id = s.player_id AND pm3.match_id = s.match_id AND pm3.metric_name = 'normalized_defensive_dependency'
        LEFT JOIN player_metrics pm4 ON pm4.player_id = s.player_id AND pm4.match_id = s.match_id AND pm4.metric_name = 'normalized_aerial_dominance'
        LEFT JOIN player_metrics pm5 ON pm5.player_id = s.player_id AND pm5.match_id = s.match_id AND pm5.metric_name = 'offensive_dependency'
        LEFT JOIN player_metrics pm7 ON pm7.player_id = s.player_id AND pm7.match_id = s.match_id AND pm7.metric_name = 'normalized_final_third_activity'
        LEFT JOIN player_metrics pm8 ON pm8.player_id = s.player_id AND pm8.match_id = s.match_id AND pm8.metric_name = 'normalized_combined_dependency'

        WHERE s.player_id = %s AND s.match_id = %s
    """

    result = execute_query(query, (player_id, match_id), fetch_one=True) or {}
    logger.info(f"Fetched {len(result)} stat fields for player {player_id} in match {match_id}.")
    return result



def fetch_positions_for_player_match(player_id, match_id):
    logger.info(f"Fetching positions for player {player_id} in match {match_id}...")
    query = """
    SELECT DISTINCT position_id
    FROM player_positions_in_match
    WHERE player_id = %s AND match_id = %s
    """
    rows = execute_query(query, (player_id, match_id))
    positions = [row["position_id"] for row in rows]
    logger.info(f"Player {player_id} played in positions: {positions}")
    return positions

def fetch_roles_for_position(position_id):
    logger.info(f"Fetching roles for position {position_id}...")
    query = """
    SELECT role_id
    FROM position_roles
    WHERE position_id = %s
    """
    rows = execute_query(query, (position_id,))
    roles = [row["role_id"] for row in rows]
    logger.info(f"Position {position_id} is linked to roles: {roles}")
    return roles

