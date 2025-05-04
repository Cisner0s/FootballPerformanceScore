from field_player_rating_system.data.db_connection import get_db_cursor
from field_player_rating_system.utils.log_config import setup_logger

logger = setup_logger('fp_rating_storage', 'fp_rating_storage.log')

def store_field_player_ratings(player_id, role_id, match_id, scores, final_score):
    """
    Stores the calculated field player rating in the database.

    Args:
        player_id (int): ID of the field player.
        role_id (int): ID of the role.
        match_id (int): ID of the match.
        scores (dict): Dictionary with module scores.
        final_score (float): Final normalized score between 4 and 9.9.
    """
    query = """
    INSERT INTO field_player_ratings (
        player_id, role_id, match_id, rating,
        defensive_performance, offensive_contribution, playmaking,
        dribbling_and_carrying, reliability, discipline, created_at
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
    ON DUPLICATE KEY UPDATE
        rating = VALUES(rating),
        defensive_performance = VALUES(defensive_performance),
        offensive_contribution = VALUES(offensive_contribution),
        playmaking = VALUES(playmaking),
        dribbling_and_carrying = VALUES(dribbling_and_carrying),
        reliability = VALUES(reliability),
        discipline = VALUES(discipline),
        created_at = NOW();
    """

    try:
        with get_db_cursor() as (cursor, _):
            cursor.execute(query, (
                player_id, role_id, match_id, final_score,
                scores["defensive"], scores["offensive"], scores["playmaking"],
                scores["dribbling"], scores["reliability"], scores["discipline"]
            ))
        logger.info(f"✅ Field player rating stored (Player {player_id}, Match {match_id}, Role {role_id}): {final_score:.2f}")
    except Exception as e:
        logger.error(f"❌ Error storing field player rating (Player {player_id}, Match {match_id}, Role {role_id}): {e}")
        raise