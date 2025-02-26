from gk_rating_system.data.db_connection import get_db_cursor, logger

def fetch_all_matches():
    """
    Retrieves all match IDs from the database.

    Returns:
        list: A list of match IDs.
    """
    query = "SELECT match_id FROM matches"

    try:
        with get_db_cursor() as (cursor, _):
            cursor.execute(query)
            matches = cursor.fetchall()
        return [match["match_id"] for match in matches]
    except Exception as e:
        logger.error(f"❌ Error fetching matches: {e}")
        raise


def fetch_goalkeepers_for_match(match_id):
    """
    Retrieves all goalkeepers who played in a given match.

    Args:
        match_id (int): The match ID.

    Returns:
        list: A list of dictionaries containing player_id, position_id, and role_id.
    """
    query = """
    SELECT DISTINCT p.player_id, ppm.position_id, pr.role_id
    FROM players p
    JOIN player_positions_in_match ppm ON p.player_id = ppm.player_id
    JOIN positions pos ON ppm.position_id = pos.position_id
    JOIN position_roles pr ON pos.position_id = pr.position_id
    WHERE ppm.match_id = %s AND pos.abbreviation = 'GK'
    """

    try:
        with get_db_cursor() as (cursor, _):
            cursor.execute(query, (match_id,))
            goalkeepers = cursor.fetchall()
        return goalkeepers
    except Exception as e:
        logger.error(f"❌ Error fetching goalkeepers for match {match_id}: {e}")
        raise


def fetch_goalkeeper_stats(player_id, match_id):
    """
    Retrieves the goalkeeper's statistics for a specific match.

    Args:
        player_id (int): The goalkeeper's ID.
        match_id (int): The match ID.

    Returns:
        dict: A dictionary containing the goalkeeper's stats, or None if no stats are found.
    """
    query = """
    SELECT gk_shots_on_target_against, gk_goals_against, gk_saves, gk_save_pct, gk_psxg,
           gk_passes_completed_launched, gk_passes_launched, gk_passes_pct_launched,
           gk_passes_length_avg, gk_goal_kicks, gk_pct_goal_kicks_launched, gk_goal_kick_length_avg,
           gk_crosses, gk_crosses_stopped, gk_crosses_stopped_pct, gk_def_actions_outside_pen_area,
           gk_avg_distance_def_actions
    FROM goalkeeper_stats
    WHERE player_id = %s AND match_id = %s
    """

    try:
        with get_db_cursor() as (cursor, _):
            cursor.execute(query, (player_id, match_id))
            result = cursor.fetchone()
        if not result:
            logger.warning(f"⚠️ No stats found for Player {player_id} in Match {match_id}")
        return result
    except Exception as e:
        logger.error(f"❌ Error fetching stats for Player {player_id}, Match {match_id}: {e}")
        raise


if __name__ == "__main__":
    print("Fetching all matches...")
    matches = fetch_all_matches()
    print(f"Matches found: {matches}")

    if matches:
        match_id = matches[0]  # Select the first match for testing
        print(f"Fetching goalkeepers for match {match_id}...")
        goalkeepers = fetch_goalkeepers_for_match(match_id)
        print(f"Goalkeepers found: {goalkeepers}")

        if goalkeepers:
            player_id = goalkeepers[0]['player_id']  # Select the first goalkeeper for testing
            print(f"Fetching stats for player {player_id} in match {match_id}...")
            stats = fetch_goalkeeper_stats(player_id, match_id)
            print(f"Stats found: {stats}")