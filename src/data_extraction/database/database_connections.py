from contextlib import contextmanager

import mysql.connector

from data_extraction.utils.log_config import setup_logger

# Configure logger for database_connections
logger = setup_logger('database_connections', 'database_connections.log')


def connect_to_db():
    """
    Establish a connection to the database.

    Returns:
        mysql.connector.connection: Database connection object.
    """
    try:
        logger.info("Connecting to the database")
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            database="football_performance_score_database"
        )
        logger.info("Successfully connected to the database")
        return connection
    except mysql.connector.Error as e:
        logger.error(f"Error connecting to the database: {e}")
        raise


@contextmanager
def get_db_cursor():
    """
    Context manager to get a database cursor.

    Yields:
        tuple: A tuple containing the cursor and connection.
    """
    connection = connect_to_db()
    cursor = connection.cursor()
    try:
        yield cursor, connection
    except Exception as e:
        connection.rollback()
        logger.error(f"Database error: {e}")
    finally:
        cursor.close()
        connection.close()
        logger.info("Database connection closed")


def insert_league_data(cursor, league_name, league_code, country, image_path):
    """
    Insert league data into the database.

    Args:
        cursor (mysql.connector.cursor): Database cursor.
        league_name (str): Name of the league.
        league_code (str): Unique code for the league.
        country (str): Country of the league.
        image_path (str): Path to the league image.

    Returns:
        int: ID of the inserted league.
    """
    query = """
    INSERT INTO leagues (name, league_code, country, image_path)
    VALUES (%s, %s, %s, %s)
    """
    try:
        cursor.execute(query, (league_name, league_code, country, image_path))
        logger.info(f"League data inserted: {league_name}, {league_code}")
        return cursor.lastrowid
    except Exception as e:
        logger.error(f"Error inserting league data: {e}")
        raise


def get_league_from_db(cursor, league_code):
    """
    Retrieve league ID from the database using league code.

    Args:
        cursor (mysql.connector.cursor): Database cursor.
        league_code (str): Unique code for the league.

    Returns:
        tuple or None: League ID if found, else None.
    """
    query = "SELECT league_id FROM leagues WHERE league_code = %s"
    try:
        cursor.execute(query, (league_code,))
        result = cursor.fetchone()
        logger.info(f"Retrieved league ID for code: {league_code}")
        return result
    except Exception as e:
        logger.error(f"Error fetching league ID for code {league_code}: {e}")
        return None


def insert_team_data(cursor, league_id, name, team_code, manager, image_path, created_at):
    """
    Insert team data into the database.

    Args:
        cursor (mysql.connector.cursor): Database cursor.
        league_id (int): ID of the league the team belongs to.
        name (str): Team name.
        team_code (str): Unique team code.
        manager (str): Team manager.
        image_path (str): Path to the team image.
        created_at (str): Timestamp when the team was created.

    Returns:
        int: ID of the inserted team.
    """
    query = """
    INSERT INTO teams (name, league_id, team_code, manager, image_path, created_at)
    VALUES (%s, %s, %s, %s, %s, %s)
    """
    try:
        cursor.execute(query, (name, league_id, team_code, manager, image_path, created_at))
        team_id = cursor.lastrowid
        logger.info(f"Team '{name}' inserted successfully with ID {team_id}.")
        return team_id
    except Exception as e:
        logger.error(f"Error inserting team '{name}': {e}")
        raise


def insert_players_and_positions(cursor, players, player_positions):
    """
    Insert player data and their positions into the database.

    Args:
        cursor (mysql.connector.cursor): Database cursor.
        players (list): List of player dictionaries containing player details.
        player_positions (list): List of positions to be assigned to players.

    Returns:
        None
    """
    position_map = {
        1: "PO",  # Porteros
        2: "DC",  # Defensa central
        3: "LI",  # Lateral izquierdo
        4: "LD",  # Lateral derecho
        5: "LT",  # Defensores laterales
        6: "DF",  # Defensores
        7: "MCD",  # Mediocampistas defensivos
        8: "MC",  # Mediocampistas centrales
        9: "CI",  # Centrocampistas izquierdos
        10: "CD",  # Centrocampistas derechos
        11: "INT",  # Volantes
        12: "MCO",  # Centrocampistas de ataque
        13: "CC",  # Centrocampistas
        14: "VI",  # Volantes izquierdos
        15: "VD",  # Volantes derechos
        16: "DL"  # Delanteros
    }

    for player in players:
        try:
            # Insert player
            query = """
            INSERT INTO players (team_id, first_name, last_name, player_code, nationality, birth_date, image_path, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                player["team_id"],
                player["first_name"],
                player["last_name"],
                player["player_code"],
                player["nationality"],
                player["birth_date"],
                player["image_path"],
                player["created_at"]
            ))

            player_id = cursor.lastrowid
            logger.info(
                f"Player '{player['first_name']} {player['last_name']}' inserted successfully with ID {player_id}.")

            # Process positions
            position_ids = [k for k, v in position_map.items() if v in player_positions]

            if not position_ids:
                logger.warning(
                    f"No valid positions found for player '{player['first_name']} {player['last_name']}': {player_positions}")
                continue

            for position_id in position_ids:
                query = "INSERT INTO player_positions (player_id, position_id) VALUES (%s, %s)"
                cursor.execute(query, (player_id, position_id))
                logger.info(f"Position '{position_map[position_id]}' inserted for player with ID {player_id}.")

        except Exception as e:
            logger.error(f"Error inserting player '{player['first_name']} {player['last_name']}': {e}")
            continue


def insert_match(match_code, home_team_id, away_team_id, match_date, home_score, away_score, stadium):
    """
    Insert match data into the database.

    Args:
        match_code (str): Unique match identifier.
        home_team_id (int): Home team ID.
        away_team_id (int): Away team ID.
        match_date (str): Match date.
        home_score (int): Home team score.
        away_score (int): Away team score.
        stadium (str): Stadium name.

    Returns:
        int: ID of the inserted match.
    """
    query = """
    INSERT INTO matches (match_code, home_team_id, away_team_id, match_date, home_score, away_score, stadium)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    data = (match_code, home_team_id, away_team_id, match_date, home_score, away_score, stadium)

    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, data)
            connection.commit()
            match_id = cursor.lastrowid
            logger.info(f"Match data inserted successfully: {match_code}")
            return match_id
        except Exception as e:
            logger.error(f"Error inserting match data: {e}")
            raise


def get_team_id_by_code(team_code):
    """
    Retrieve the team ID using the team code.

    Args:
        team_code (str): Unique team code.

    Returns:
        int or None: Team ID if found, else None.
    """
    query = """
    SELECT team_id
    FROM teams
    WHERE team_code = %s
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, (team_code,))
            result = cursor.fetchone()
            if result:
                logger.info(f"Retrieved team ID for code: {team_code}")
                return result[0]
            else:
                logger.warning(f"No team found for code: {team_code}")
                return None
        except Exception as e:
            logger.error(f"Error querying team ID for code {team_code}: {e}")
            return None


def get_player_id_by_name_and_team(player_name, player_surname, team_code):
    """
    Retrieve the player ID using the player name and team code.

    Args:
        player_name (str): Player's first name.
        player_surname (str): Player's last name.
        team_code (str): Team's unique code.

    Returns:
        int or None: Player ID if found, else None.
    """
    query = """
    SELECT player_id
    FROM players
    WHERE first_name = %s AND last_name = %s AND team_id = (
        SELECT team_id FROM teams WHERE team_code = %s
    )
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, (player_name, player_surname, team_code))
            result = cursor.fetchone()
            if result:
                logger.info(f"Retrieved player ID for {player_name} {player_surname} in team {team_code}")
                return result[0]
            else:
                logger.warning(f"No player found for {player_name} {player_surname} in team {team_code}")
                return None
        except Exception as e:
            logger.error(f"Error fetching player ID for {player_name} {player_surname} in team {team_code}: {e}")
            return None


def insert_player_stats(match_id, player_id, jersey_number, positions, minutes_played, goals, assists, yellow_cards,
                        red_cards):
    """
    Insert player statistics and their positions for a match.

    Args:
        match_id (int): Match ID.
        player_id (int): Player ID.
        jersey_number (int): Player's jersey number.
        positions (list): List of player positions.
        minutes_played (int): Minutes played by the player.
        goals (int): Goals scored by the player.
        assists (int): Assists by the player.
        yellow_cards (int): Yellow cards received.
        red_cards (int): Red cards received.

    Returns:
        int or None: Statistics ID if insertion is successful, else None.
    """
    stats_query = """
    INSERT INTO stats (match_id, player_id, jersey_number, minutes_played, goals, assists, yellow_cards, red_cards)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    stats_data = (match_id, player_id, jersey_number, minutes_played, goals, assists, yellow_cards, red_cards)

    position_map = {
        1: "PO",  # Porteros
        2: "DC",  # Defensa central
        3: "LI",  # Lateral izquierdo
        4: "LD",  # Lateral derecho
        5: "LT",  # Defensores laterales
        6: "DF",  # Defensores
        7: "MCD",  # Mediocampistas defensivos
        8: "MC",  # Mediocampistas centrales
        9: "CI",  # Centrocampistas izquierdos
        10: "CD",  # Centrocampistas derechos
        11: "INT",  # Volantes
        12: "MCO",  # Centrocampistas de ataque
        13: "CC",  # Centrocampistas
        14: "VI",  # Volantes izquierdos
        15: "VD",  # Volantes derechos
        16: "DL"  # Delanteros
    }

    position_query = """
    INSERT INTO player_positions_in_match (player_id, match_id, position_id)
    VALUES (%s, %s, %s)
    """

    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(stats_query, stats_data)
            stats_id = cursor.lastrowid
            logger.info(f"Stats successfully inserted for player_id {player_id} in match_id {match_id}")

            if positions:
                position_ids = [k for k, v in position_map.items() if v in positions]
                if not position_ids:
                    logger.warning(f"No valid position IDs found for positions: {positions}")
                    return None

                for position_id in position_ids:
                    position_data = (player_id, match_id, position_id)
                    cursor.execute(position_query, position_data)
                    logger.info(
                        f"Position {position_map[position_id]} (ID: {position_id}) inserted for player_id {player_id} in match_id {match_id}")

            connection.commit()
            return stats_id

        except Exception as e:
            connection.rollback()
            logger.error(f"Error inserting stats or positions for player_id {player_id} in match_id {match_id}: {e}")
            return None


def insert_passing_stats(data):
    """
    Insert passing statistics into the database.

    Args:
        data (dict): Passing statistics data.

    Returns:
        None
    """
    query = """
    INSERT INTO stats_passing (
        stats_id, passes_completed, passes_attempted, pass_completion_pct, passes_total_distance,
        passes_progressive_distance, passes_completed_short, passes_attempted_short, pass_completion_pct_short,
        passes_completed_medium, passes_attempted_medium, pass_completion_pct_medium,
        passes_completed_long, passes_attempted_long, pass_completion_pct_long, assists,
        expected_assisted_goals, expected_assists, key_passes, passes_into_final_third,
        passes_into_penalty_area, crosses_into_penalty_area, progressive_passes
    ) VALUES (
       %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, tuple(data.values()))
            connection.commit()
            logger.info(f"Passing stats inserted successfully for stats_id {data['stats_id']}")
        except Exception as e:
            logger.error(f"Error inserting passing stats: {e}")


def insert_summary_stats(data):
    """
    Insert summary statistics into the database.

    Args:
        data (dict): Summary statistics data.

    Returns:
        None
    """
    query = """
    INSERT INTO stats_summary (
        stats_id, goals, assists, yellow_cards, red_cards, penalties_scored, penalties_attempted, shots,
        shots_on_target, touches, tackles, interceptions, blocks, xG, npxG, xAG, shot_creating_actions,
        goal_creating_actions, passes_completed, passes_attempted, pass_completion_rate, progressive_passes,
        carries, progressive_carries, take_ons_attempted, take_ons_successful
    ) VALUES (
       %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, tuple(data.values()))
            connection.commit()
            logger.info(f"Summary stats inserted successfully for stats_id {data['stats_id']}")
        except Exception as e:
            logger.error(f"Error inserting summary stats: {e}")


def insert_passing_types_stats(data):
    """
    Insert passing types statistics into the database.

    Args:
        data (dict): Passing types statistics data.

    Returns:
        None
    """
    query = """
    INSERT INTO stats_pass_types (
        stats_id, passes_live, passes_dead, passes_free_kicks, through_balls, passes_switches, crosses,
        throw_ins, corner_kicks, corner_kicks_in, corner_kicks_out, corner_kicks_straight, passes_completed,
        passes_offside, passes_blocked
    ) VALUES (
       %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, tuple(data.values()))
            connection.commit()
            logger.info(f"Passing types stats inserted successfully for stats_id {data['stats_id']}")
        except Exception as e:
            logger.error(f"Error inserting passing types stats: {e}")


def insert_defensive_actions_stats(data):
    """
    Insert defensive actions statistics into the database.

    Args:
        data (dict): Defensive actions statistics data.

    Returns:
        None
    """
    query = """
    INSERT INTO stats_defensive_actions (
        stats_id, tackles, tackles_won, tackles_def_3rd, tackles_mid_3rd, tackles_att_3rd,
        challenge_won, challenges, challenge_tackles_pct, challenges_lost, blocks, blocked_shots,
        blocked_passes, interceptions, tackles_interceptions, clearances, errors
    ) VALUES (
       %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, tuple(data.values()))
            connection.commit()
            logger.info(f"Defensive actions stats inserted successfully for stats_id {data['stats_id']}")
        except Exception as e:
            logger.error(f"Error inserting defensive actions stats: {e}")


def insert_possession_stats(data):
    """
    Insert possession statistics into the database.

    Args:
        data (dict): Possession statistics data.

    Returns:
        None
    """
    query = """
    INSERT INTO stats_possession (
        stats_id, touches, touches_def_pen_area, touches_def_3rd, touches_mid_3rd, touches_att_3rd,
        touches_att_pen_area, touches_live_ball, take_ons_attempted, take_ons_successful,
        take_ons_successful_pct, take_ons_tackled, take_ons_tackled_pct, carries, carries_distance,
        carries_progressive_distance, progressive_carries, carries_into_final_third,
        carries_into_penalty_area, miscontrols, dispossessed, passes_received, progressive_passes_received
    ) VALUES (
       %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, tuple(data.values()))
            connection.commit()
            logger.info(f"Possession stats inserted successfully for stats_id {data['stats_id']}")
        except Exception as e:
            logger.error(f"Error inserting possession stats: {e}")


def insert_miscellaneous_stats(data):
    """
    Insert miscellaneous statistics into the database.

    Args:
        data (dict): Miscellaneous statistics data.

    Returns:
        None
    """
    query = """
    INSERT INTO stats_miscellaneous (
        stats_id, cards_yellow, cards_red, cards_yellow_red, fouls_committed, fouls_drawn,
        offsides, crosses, interceptions, tackles_won, penalty_kicks_won, penalty_kicks_conceded,
        own_goals, ball_recoveries, aerials_won, aerials_lost, aerials_won_pct
    ) VALUES (
       %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, tuple(data.values()))
            connection.commit()
            logger.info(f"Miscellaneous stats inserted successfully for stats_id {data['stats_id']}")
        except Exception as e:
            logger.error(f"Error inserting miscellaneous stats: {e}")


def insert_goalkeeper_stats(data):
    """
    Insert goalkeeper statistics into the database.

    Args:
        data (dict): Goalkeeper statistics data.

    Returns:
        None
    """
    query = """
    INSERT INTO goalkeeper_stats (
        player_id, match_id, minutes_played, gk_shots_on_target_against, gk_goals_against, gk_saves,
        gk_save_pct, gk_psxg, gk_passes_completed_launched, gk_passes_launched, gk_passes_pct_launched,
        gk_passes, gk_passes_throws, gk_pct_passes_launched, gk_passes_length_avg, gk_goal_kicks,
        gk_pct_goal_kicks_launched, gk_goal_kick_length_avg, gk_crosses, gk_crosses_stopped,
        gk_crosses_stopped_pct, gk_def_actions_outside_pen_area, gk_avg_distance_def_actions
    ) VALUES (
       %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, tuple(data.values()))
            connection.commit()
            logger.info(
                f"Goalkeeper stats inserted successfully for player_id {data['player_id']} and match_id {data['match_id']}")
        except Exception as e:
            logger.error(f"Error inserting goalkeeper stats: {e}")
