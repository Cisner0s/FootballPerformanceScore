from gk_rating_system.data.db_connection import get_db_cursor, logger

def store_goalkeeper_ratings(player_id, position_id, role_id, match_id, scores, final_score):
    """
    Stores the calculated goalkeeper rating in the database.

    Args:
        player_id (int): ID of the goalkeeper.
        position_id (int): ID of the position (should be the ID for goalkeepers).
        role_id (int): ID of the role (e.g., traditional goalkeeper or sweeper-keeper).
        match_id (int): ID of the match.
        scores (dict): Dictionary containing individual section scores.
        final_score (float): The final calculated rating.
    """
    query = """
    INSERT INTO goalkeeper_ratings (
        player_id, position_id, role_id, match_id, rating, 
        basic_performance, out_of_area_actions, footwork, 
        reliability, discipline, offensive_participation, created_at
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
    ON DUPLICATE KEY UPDATE
        rating = VALUES(rating),
        basic_performance = VALUES(basic_performance),
        out_of_area_actions = VALUES(out_of_area_actions),
        footwork = VALUES(footwork),
        reliability = VALUES(reliability),
        discipline = VALUES(discipline),
        offensive_participation = VALUES(offensive_participation),
        created_at = NOW();
    """

    try:
        with get_db_cursor() as (cursor, _):
            cursor.execute(query, (
                player_id, position_id, role_id, match_id, final_score,
                scores["basic_performance"], scores["out_of_area_actions"], scores["footwork"],
                scores["reliability"], scores["discipline"], scores["offensive_participation"]
            ))
        logger.info(f"✅ Rating stored successfully (Player {player_id}, Match {match_id}, Role {role_id}): {final_score:.2f}")
    except Exception as e:
        logger.error(f"❌ Error storing rating (Player {player_id}, Match {match_id}, Role {role_id}): {e}")
        raise
