from field_player_rating_system.calculator.defensive_performance import calculate_tackling
from field_player_rating_system.data.db_connection import get_db_cursor

ROLE = "central_defender"

def test_tackling_debug_factors():
    query = """
        SELECT 
            sda.tackles,
            sda.tackles_won,
            sda.tackles_def_3rd,
            sda.tackles_mid_3rd,
            sda.tackles_att_3rd,
            pm1.metric_value AS normalized_team_defensive_activity,
            pm2.metric_value AS normalized_team_difficulty_index,
            mm.metric_value AS match_intensity,
            p.first_name,
            p.last_name,
            pos.name AS position_name
        FROM stats_defensive_actions sda
        JOIN stats s ON s.stats_id = sda.stats_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN position_roles pr ON pr.position_id = ppim.position_id
        JOIN players p ON p.player_id = s.player_id
        JOIN positions pos ON pos.position_id = ppim.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'normalized_team_defensive_activity'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'normalized_team_difficulty_index'
        LEFT JOIN match_metrics mm ON mm.match_id = s.match_id AND mm.metric_name = 'match_intensity'
        WHERE pr.role_id = 3
        AND sda.tackles IS NOT NULL
        LIMIT 50;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        rows = cursor.fetchall()

        for row in rows:
            stats = {
                "tackles": row["tackles"] or 0,
                "tackles_won": row["tackles_won"] or 0,
                "tackles_def_3rd": row["tackles_def_3rd"] or 0,
                "tackles_mid_3rd": row["tackles_mid_3rd"] or 0,
                "tackles_att_3rd": row["tackles_att_3rd"] or 0,
                "normalized_team_defensive_activity": row["normalized_team_defensive_activity"] or 0.5,
                "normalized_team_difficulty_index": row["normalized_team_difficulty_index"] or 0.5,
                "match_intensity": row["match_intensity"] or 1.0
            }

            success_rate = stats["tackles_won"] / stats["tackles"] if stats["tackles"] else 0.3
            volume_factor = min(stats["tackles_won"] / 4, 2.0)
            total = stats["tackles_won"]
            if total > 0:
                weighted_sector = (
                    0.6 * stats["tackles_def_3rd"] +
                    0.3 * stats["tackles_mid_3rd"] +
                    0.1 * stats["tackles_att_3rd"]
                ) / total
            else:
                weighted_sector = 0.5

            weighted_sector = min(max(weighted_sector, 0.5), 1.0)

            dact = stats["normalized_team_defensive_activity"]
            dif = stats["normalized_team_difficulty_index"]
            intensity = stats["match_intensity"]
            context_factor = 1 + 0.2 * ((dact + (1 - dif) + intensity) / 3 - 1)
            context_factor = min(max(context_factor, 0.9), 1.1)

            final_score = calculate_tackling(stats, ROLE)

            print(f"\nPlayer: {row['first_name']} {row['last_name']} - Position: {row['position_name']}")
            print(f"  Tackles: {stats['tackles']}, Won: {stats['tackles_won']}")
            print(f"  Success Rate: {success_rate:.2f}")
            print(f"  Volume Factor: {volume_factor:.2f}")
            print(f"  Sector Score: {weighted_sector:.2f}")
            print(f"  Context Factor: {context_factor:.2f}")
            print(f"  ➤ Final Tackling Score: {final_score:.4f}")

