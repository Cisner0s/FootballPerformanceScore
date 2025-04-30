import matplotlib.pyplot as plt
from field_player_rating_system.data.db_connection import get_db_cursor
from field_player_rating_system.calculator.discipline import calculate_discipline

ROLE = "central_defender"

def test_discipline_real_data_distribution():
    query = """
        SELECT 
            s.yellow_cards,
            s.red_cards,
            sm.fouls_committed,
            mm.metric_value AS match_intensity
        FROM stats s
        JOIN stats_miscellaneous sm ON sm.stats_id = s.stats_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN position_roles pr ON pr.position_id = ppim.position_id
        LEFT JOIN match_metrics mm ON mm.match_id = s.match_id AND mm.metric_name = 'match_intensity'
        WHERE pr.role_id = 3
        LIMIT 5000;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        rows = cursor.fetchall()

    scores = []
    for row in rows:
        stats = {
            "yellow_cards": row["yellow_cards"] or 0,
            "red_cards": row["red_cards"] or 0,
            "fouls_committed": row["fouls_committed"] or 0,
            "match_intensity": row["match_intensity"] or 1.0
        }
        score = calculate_discipline(stats, ROLE)
        scores.append(score)

    plt.figure(figsize=(10, 6))
    plt.hist(scores, bins=20, color='skyblue', edgecolor='black')
    plt.title("Discipline Score Distribution (Real DB Data)")
    plt.xlabel("Discipline Score")
    plt.ylabel("Number of Players")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.show()
