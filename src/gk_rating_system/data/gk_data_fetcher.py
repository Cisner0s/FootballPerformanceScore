from gk_rating_system.data.db_connection import get_db_cursor
from gk_rating_system.utils.log_config import setup_logger

logger = setup_logger('gk_data_fetcher', 'gk_data_fetcher.log')

def execute_query(query, params=None, fetch_one=False):
    """
    Executes a database query and returns the results.

    Args:
        query (str): The SQL query to execute.
        params (tuple, optional): Parameters for the query.
        fetch_one (bool, optional): If True, fetches a single result. Otherwise, fetches all.

    Returns:
        list or dict: The query results, either a list of rows or a single row.
    """
    try:
        with get_db_cursor() as (cursor, _):
            cursor.execute(query, params or ())
            return cursor.fetchone() if fetch_one else cursor.fetchall()
    except Exception as e:
        logger.error(f"❌ Error executing query: {query} | Params: {params} | Error: {e}")
        raise

def fetch_all_matches():
    """Retrieves all match IDs from the database."""
    query = "SELECT match_id FROM matches"
    matches = execute_query(query)
    return [match["match_id"] for match in matches]

def fetch_goalkeepers_for_match(match_id):
    """Retrieves all goalkeepers who played in a given match."""
    query = """
    SELECT DISTINCT p.player_id, ppm.position_id, pr.role_id
    FROM players p
    JOIN player_positions_in_match ppm ON p.player_id = ppm.player_id
    JOIN positions pos ON ppm.position_id = pos.position_id
    JOIN position_roles pr ON pos.position_id = pr.position_id
    WHERE ppm.match_id = %s AND pos.abbreviation = 'GK'
    """
    return execute_query(query, (match_id,))

def fetch_goalkeeper_stats(player_id, match_id):
    """Retrieves the goalkeeper's statistics for a specific match."""
    query = """
        SELECT 
            gk.gk_shots_on_target_against, gk.gk_goals_against, gk.gk_saves, gk.gk_save_pct, gk.gk_psxg,
            gk.gk_passes_completed_launched, gk.gk_passes_launched, gk.gk_passes_pct_launched,
            gk.gk_passes_length_avg, gk.gk_goal_kicks, gk.gk_pct_goal_kicks_launched, gk.gk_goal_kick_length_avg,
            gk.gk_crosses, gk.gk_crosses_stopped, gk.gk_crosses_stopped_pct,
            gk.gk_def_actions_outside_pen_area, gk.gk_avg_distance_def_actions,
        
            COALESCE(SUM(sda.challenges), 0) AS challenges,
            COALESCE(SUM(sda.blocked_shots), 0) AS blocked_shots,
            COALESCE(SUM(sda.blocked_passes), 0) AS blocked_passes,
            COALESCE(SUM(sda.interceptions), 0) AS interceptions,
            COALESCE(SUM(sda.tackles_won), 0) AS tackles_won,
            sda.errors, 
            sda.clearances,  
            
            spass.pass_completion_pct_short,
            spass.pass_completion_pct_medium,
            spass.pass_completion_pct_long,
            spass.progressive_passes,
            spass.passes_into_final_third,
            spass.passes_into_penalty_area,
            spass.key_passes,
        
            spt.passes_live,
            spt.passes_dead,
            spt.passes_free_kicks,
            spt.through_balls,
            spt.passes_switches,
            spt.crosses,
            spt.throw_ins,
            spt.corner_kicks_in,
            spt.corner_kicks_out,
            spt.corner_kicks_straight,
            
            sp.touches_def_pen_area,
            sp.carries_distance,
            sp.carries_progressive_distance,
            sp.take_ons_attempted,
            sp.take_ons_successful_pct,
            sp.miscontrols,
            sp.dispossessed,
            sp.touches_live_ball,
            
            sm.penalty_kicks_conceded,
            sm.own_goals,
            sm.fouls_committed,
            
            s.yellow_cards,
            s.red_cards,
            s.goals,
            s.assists,
            
            tm1.metric_value AS team_offensive_efficiency,
            tm2.metric_value AS team_defensive_activity,
            tm3.metric_value AS avg_goals_conceded,
            mm.metric_value AS match_intensity,
            pm.metric_value AS saving_performance,
            rtm.metric_value AS rival_team_difficulty_index
        
        FROM goalkeeper_stats gk
        JOIN players p ON gk.player_id = p.player_id
        JOIN teams t ON p.team_id = t.team_id
        JOIN matches m ON gk.match_id = m.match_id
        
        LEFT JOIN stats s ON s.player_id = p.player_id AND s.match_id = gk.match_id
        LEFT JOIN stats_defensive_actions sda ON s.stats_id = sda.stats_id
        LEFT JOIN stats_passing spass ON s.stats_id = spass.stats_id
        LEFT JOIN stats_pass_types spt ON s.stats_id = spt.stats_id
        LEFT JOIN stats_possession sp ON s.stats_id = sp.stats_id
        LEFT JOIN stats_miscellaneous sm ON s.stats_id = sm.stats_id

        LEFT JOIN team_metrics tm1 ON t.team_id = tm1.team_id AND t.league_id = tm1.league_id AND tm1.metric_name = 'normalized_team_offensive_efficiency'
        LEFT JOIN team_metrics tm2 ON t.team_id = tm2.team_id AND t.league_id = tm2.league_id AND tm2.metric_name = 'normalized_team_defensive_activity'
        LEFT JOIN team_metrics tm3 ON t.team_id = tm3.team_id AND t.league_id = tm3.league_id AND tm3.metric_name = 'normalized_avg_goals_conceded'
        
        LEFT JOIN match_metrics mm ON gk.match_id = mm.match_id AND mm.metric_name = 'normalized_match_intensity'
        LEFT JOIN player_metrics pm ON gk.player_id = pm.player_id AND gk.match_id = pm.match_id AND pm.metric_name = 'normalized_saving_performance'
        
        LEFT JOIN team_metrics rtm ON rtm.metric_name = 'normalized_team_difficulty_index' AND (
            (p.team_id = m.home_team_id AND rtm.team_id = m.away_team_id) OR
            (p.team_id = m.away_team_id AND rtm.team_id = m.home_team_id)
        )
        
        WHERE gk.player_id = %s AND gk.match_id = %s
        GROUP BY gk.player_id, gk.match_id;

    """
    stats = execute_query(query, (player_id, match_id), fetch_one=True)
    if not stats:
        logger.warning(f"⚠️ No stats found for Player {player_id} in Match {match_id}")
    return stats

if __name__ == "__main__":
    print("Fetching all matches...")
    matches = fetch_all_matches()
    print(f"Matches found: {matches}")

    if matches:
        match_id = matches[0]
        print(f"Fetching goalkeepers for match {match_id}...")
        goalkeepers = fetch_goalkeepers_for_match(match_id)
        print(f"Goalkeepers found: {goalkeepers}")

        if goalkeepers:
            player_id = goalkeepers[0]['player_id']
            print(f"Fetching stats for player {player_id} in match {match_id}...")
            stats = fetch_goalkeeper_stats(player_id, match_id)
            print(f"Stats found: {stats}")
