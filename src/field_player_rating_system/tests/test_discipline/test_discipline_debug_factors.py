from field_player_rating_system.data.db_connection import get_db_cursor
from field_player_rating_system.calculator.discipline import calculate_discipline

ROLE = "central_defender"

def test_discipline_debug_factors():
    query = """
        SELECT 
            p.first_name,
            p.last_name,
            pos.name AS position_name,
            s.yellow_cards,
            s.red_cards,
            sm.fouls_committed,
            mm.metric_value AS match_intensity
        FROM stats s
        JOIN players p ON p.player_id = s.player_id
        JOIN stats_miscellaneous sm ON sm.stats_id = s.stats_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN positions pos ON pos.position_id = ppim.position_id
        JOIN position_roles pr ON pr.position_id = pos.position_id
        LEFT JOIN match_metrics mm ON mm.match_id = s.match_id AND mm.metric_name = 'match_intensity'
        WHERE pr.role_id = 3
        LIMIT 50;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        rows = cursor.fetchall()

        for row in rows:
            stats = {
                "yellow_cards": row["yellow_cards"] or 0,
                "red_cards": row["red_cards"] or 0,
                "fouls_committed": row["fouls_committed"] or 0,
                "match_intensity": row["match_intensity"] or 1.0
            }

            score = calculate_discipline(stats, ROLE)

            print(f"\nPlayer: {row['first_name']} {row['last_name']} - Position: {row['position_name']}")
            print(f"  Yellow Cards: {stats['yellow_cards']}, Red Cards: {stats['red_cards']}, Fouls: {stats['fouls_committed']}")
            print(f"  Match Intensity: {stats['match_intensity']}")
            print(f"  ➤ Final Discipline Score: {score:.4f}")
