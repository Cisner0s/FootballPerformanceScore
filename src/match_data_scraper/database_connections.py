import mysql.connector
from contextlib import contextmanager

def connect_to_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        database="football_performance_score_database"
    )

@contextmanager
def get_db_cursor():
    connection = connect_to_db()
    cursor = connection.cursor()
    try:
        yield cursor, connection
    except Exception as e:
        connection.rollback()
        print(f"Error en la base de datos: {e}")
    finally:
        cursor.close()
        connection.close()

# Método para obtener todos los enlaces ya almacenados en la base de datos
def get_existing_match_links():
    with get_db_cursor() as (cursor, _):
        cursor.execute("SELECT match_link FROM matches WHERE match_link IS NOT NULL")
        return set(row[0] for row in cursor.fetchall())  # Devuelve los enlaces existentes en un conjunto

def insert_match(match_code, home_team_id, away_team_id, match_date, home_score, away_score, stadium, match_link):
    query = """
    INSERT INTO matches (match_code, home_team_id, away_team_id, match_date, home_score, away_score, stadium, match_link)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    data = (match_code, home_team_id, away_team_id, match_date, home_score, away_score, stadium, match_link)

    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, data)
            connection.commit()
            print("Match data inserted successfully.")
            return cursor.lastrowid  # Return the auto-generated match_id
        except Exception as e:
            print(f"Error inserting match data: {e}")

def get_team_id_by_code(team_code):
    query = """
    SELECT team_id
    FROM teams
    WHERE team_code = %s
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, (team_code,))
            result = cursor.fetchone()
            return result[0] if result else None
        except Exception as e:
            print(f"Error querying team_id for team_code {team_code}: {e}")
            return None


def get_player_id_by_name_and_team(player_name,player_surname, team_code):
    query = """
    SELECT player_id
    FROM players
    WHERE first_name = %s AND last_name = %s AND team_id = (
        SELECT team_id FROM teams WHERE team_code = %s
    )
    """
    try:
        with get_db_cursor() as (cursor, connection):
            cursor.execute(query, (player_name, player_surname, team_code))
            result = cursor.fetchone()
            return result[0] if result else None
    except Exception as e:
        print(f"Error fetching player_id for player {player_name} in team {team_code}: {e}")
        return None


def insert_player_stats(match_id, player_id, jersey_number, positions, minutes_played, goals, assists, yellow_cards, red_cards):
    stats_query = """
    INSERT INTO stats (match_id, player_id, jersey_number, minutes_played, goals, assists, yellow_cards, red_cards)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    stats_data = (
        match_id,
        player_id,
        jersey_number,
        minutes_played,
        goals,
        assists,
        yellow_cards,
        red_cards
    )

    position_map = {
        1: "GK", 2: "CB", 3: "LB", 4: "RB", 5: "FB", 6: "DF",
        7: "DM", 8: "CM", 9: "LM", 10: "RM", 11: "WM", 12: "AM",
        13: "MF", 14: "LW", 15: "RW", 16: "FW"
    }

    position_query = """
    INSERT INTO player_positions_in_match (player_id, match_id, position_id)
    VALUES (%s, %s, %s)
    """

    with get_db_cursor() as (cursor, connection):
        try:
            # Start the transaction
            cursor.execute(stats_query, stats_data)
            print(f"Stats successfully inserted for player_id {player_id} in match_id {match_id}.")
            stats_id = cursor.lastrowid

            # Process and insert positions into player_positions_in_match
            if positions:
                position_ids = [k for k, v in position_map.items() if v in positions]

                if not position_ids:
                    print(f"No valid position IDs found for positions: {positions}")
                    return

                for position_id in position_ids:
                    position_data = (player_id, match_id, position_id)
                    cursor.execute(position_query, position_data)
                    print(f"Position {position_map[position_id]} (ID: {position_id}) inserted for player_id {player_id} in match_id {match_id}.")

            # Commit the transaction if everything succeeds
            connection.commit()
            return stats_id

        except Exception as e:
            # Rollback in case of any error
            connection.rollback()
            print(f"Error inserting stats or positions for player_id {player_id} in match_id {match_id}: {e}")
            raise  # Optionally re-raise the error for external handling


def insert_passing_stats(data):
    print("Valores a insertar:", tuple(data.values()))

    query = """
    INSERT INTO stats_passing (
        stats_id, passes_completed, passes_attempted, pass_completion_pct, passes_total_distance,
        passes_progressive_distance, passes_completed_short, passes_attempted_short, pass_completion_pct_short,
        passes_completed_medium, passes_attempted_medium, pass_completion_pct_medium,
        passes_completed_long, passes_attempted_long, pass_completion_pct_long, expected_assisted_goals,
        expected_assists, key_passes, passes_into_final_third, passes_into_penalty_area, crosses_into_penalty_area, 
        progressive_passes
    ) VALUES (
       %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, tuple(data.values()))  # Convert dictionary values to a tuple
            connection.commit()
            print(f"Passing stats inserted successfully for stats_id {data['stats_id']}.")
        except Exception as e:
            print(f"Error inserting passing stats: {e}")


def insert_summary_stats(data):
    query = """
    INSERT INTO stats_summary (
        stats_id, penalties_scored, penalties_attempted, shots,
        shots_on_target, xG, npxG, shot_creating_actions,
        goal_creating_actions
    ) VALUES (
       %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, tuple(data.values()))  # Convert dictionary values to a tuple
            connection.commit()
            print(f"Summary stats inserted successfully for stats_id {data['stats_id']}.")
        except Exception as e:
            print(f"Error inserting summary stats: {e}")

def insert_passing_types_stats(data):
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
            cursor.execute(query, tuple(data.values()))  # Convert dictionary values to a tuple
            connection.commit()
            print(f"Passing types stats inserted successfully for stats_id {data['stats_id']}.")
        except Exception as e:
            print(f"Error inserting passing types stats: {e}")

def insert_defensive_actions_stats(data):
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
            cursor.execute(query, tuple(data.values()))  # Convert dictionary values to a tuple
            connection.commit()
            print(f"Defensive actions stats inserted successfully for stats_id {data['stats_id']}.")
        except Exception as e:
            print(f"Error inserting defensive actions stats: {e}")

def insert_possession_stats(data):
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
            cursor.execute(query, tuple(data.values()))  # Convert dictionary values to a tuple
            connection.commit()
            print(f"Possession stats inserted successfully for stats_id {data['stats_id']}.")
        except Exception as e:
            print(f"Error inserting possession stats: {e}")

def insert_miscellaneous_stats(data):
    query = """
    INSERT INTO stats_miscellaneous (
        stats_id, cards_yellow_red, fouls_committed, fouls_drawn,
        offsides, penalty_kicks_won, penalty_kicks_conceded,
        own_goals, ball_recoveries, aerials_won, aerials_lost, aerials_won_pct
    ) VALUES (
       %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    with get_db_cursor() as (cursor, connection):
        try:
            cursor.execute(query, tuple(data.values()))  # Convert dictionary values to a tuple
            connection.commit()
            print(f"Miscellaneous stats inserted successfully for stats_id {data['stats_id']}.")
        except Exception as e:
            print(f"Error inserting miscellaneous stats: {e}")

def insert_goalkeeper_stats(data):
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
            cursor.execute(query, tuple(data.values()))  # Convert dictionary values to a tuple
            connection.commit()
            print(f"Goalkeeper stats inserted successfully for player_id {data['player_id']} and match_id {data['match_id']}.")
        except Exception as e:
            print(f"Error inserting goalkeeper stats: {e}")

