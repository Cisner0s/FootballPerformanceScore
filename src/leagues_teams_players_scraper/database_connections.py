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

def insert_league_data(cursor, league_name, league_code, country, image_path):
    query = """
    INSERT INTO leagues (name, league_code, country, image_path)
    VALUES (%s, %s, %s, %s)
    """
    cursor.execute(query, (league_name, league_code, country, image_path))
    return cursor.lastrowid

def get_league_from_db(cursor, league_code):
    query = "SELECT league_id FROM leagues WHERE league_code = %s"
    cursor.execute(query, (league_code,))
    return cursor.fetchone()

def insert_team_data(cursor, league_id, name, team_code, manager, image_path, created_at):
    query = """
    INSERT INTO teams (name, league_id, team_code, manager, image_path, created_at)
    VALUES (%s, %s, %s, %s, %s, %s)
    """
    cursor.execute(query, (name, league_id, team_code, manager, image_path, created_at))
    return cursor.lastrowid
"""
def team_id_from_database(cursor, name, league_id):
    query = "SELECT team_id FROM teams WHERE name = %s AND league_id = %s"
    cursor.execute(query, (name, league_id))
    return cursor.fetchone()
"""
def insert_players_and_positions(cursor, players, player_positions):
    # Dictionary to map positions to their IDs
    position_map = {
        1: "GK", 2: "CB", 3: "LB", 4: "RB", 5: "FB", 6: "DF",
        7: "DM", 8: "CM", 9: "LM", 10: "RM", 11: "WM", 12: "AM",
        13: "MF", 14: "LW", 15: "RW", 16: "FW"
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
            print(f"Jugador {player['first_name']} {player['last_name']} insertado con éxito con ID {player_id}.")

            # Process positions
            position_ids = [k for k, v in position_map.items() if v in player_positions]

            if not position_ids:
                print(f"No se encontraron coincidencias para las posiciones: {player_positions}")
                continue

            for position_id in position_ids:
                query = "INSERT INTO player_positions (player_id, position_id) VALUES (%s, %s)"
                cursor.execute(query, (player_id, position_id))
                print(f"Posición ({position_map[position_id]}) insertada para el jugador con ID {player_id}.")

        except Exception as e:
            print(f"Error al insertar jugador {player['first_name']} {player['last_name']}: {e}")
