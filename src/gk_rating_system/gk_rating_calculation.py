import pymysql
import json
from db_connection import connect_to_db


# Obtener estadísticas del portero en un partido
def get_goalkeeper_stats(player_id, match_id):
    connection = connect_to_db()
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    query = """
    SELECT gk_shots_on_target_against, gk_goals_against, gk_saves, gk_save_pct, gk_psxg,
           gk_passes_completed_launched, gk_passes_launched, gk_passes_pct_launched,
           gk_passes_length_avg, gk_goal_kicks, gk_pct_goal_kicks_launched, gk_goal_kick_length_avg,
           gk_crosses, gk_crosses_stopped, gk_crosses_stopped_pct, gk_def_actions_outside_pen_area,
           gk_avg_distance_def_actions
    FROM goalkeeper_stats
    WHERE player_id = %s AND match_id = %s;
    """

    cursor.execute(query, (player_id, match_id))
    result = cursor.fetchone()
    connection.close()
    return result


# Normalización Min-Max
def normalize(value, min_value, max_value):
    return (value - min_value) / (max_value - min_value) if max_value > min_value else 0


# Calcular puntuaciones
def calculate_goalkeeper_score(stats):
    if not stats:
        return None, None

    scores = {
        "basic_performance": 0.5 * normalize(stats["gk_save_pct"], 50, 100) + 0.5 * normalize(stats["gk_psxg"], -1, 1),
        "out_of_area_actions": normalize(stats["gk_def_actions_outside_pen_area"], 0, 10),
        "footwork": 0.6 * normalize(stats["gk_passes_pct_launched"], 0, 100) + 0.4 * normalize(
            stats["gk_passes_length_avg"], 20, 60),
        "reliability": 0.7 * normalize(stats["gk_crosses_stopped_pct"], 0, 100) + 0.3 * normalize(
            stats["gk_goal_kicks"], 0, 30),
        "discipline": normalize(stats["gk_goals_against"], 0, 5),
        "offensive_participation": normalize(stats["gk_passes_completed_launched"], 0, 50)
    }

    final_score = sum(scores.values()) / len(scores)
    return final_score, scores


# Guardar puntuación en la base de datos
def save_rating(player_id, match_id, scores, final_score, profile="Traditional"):
    connection = connect_to_db()
    cursor = connection.cursor()

    query = """
    INSERT INTO goalkeeper_ratings (
        player_id, match_id, profile, 
        basic_performance, out_of_area_actions, footwork, 
        reliability, discipline, offensive_participation, final_rating, calculated_at
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
    """

    cursor.execute(query, (
        player_id, match_id, profile,
        scores["basic_performance"], scores["out_of_area_actions"], scores["footwork"],
        scores["reliability"], scores["discipline"], scores["offensive_participation"], final_score
    ))

    connection.commit()
    connection.close()
