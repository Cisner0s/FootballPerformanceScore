from gk_rating_system.data.db_connection import get_db_cursor, logger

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
    SELECT gk_shots_on_target_against, gk_goals_against, gk_saves, gk_save_pct, gk_psxg,
           gk_passes_completed_launched, gk_passes_launched, gk_passes_pct_launched,
           gk_passes_length_avg, gk_goal_kicks, gk_pct_goal_kicks_launched, gk_goal_kick_length_avg,
           gk_crosses, gk_crosses_stopped, gk_crosses_stopped_pct, gk_def_actions_outside_pen_area,
           gk_avg_distance_def_actions
    FROM goalkeeper_stats
    WHERE player_id = %s AND match_id = %s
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
