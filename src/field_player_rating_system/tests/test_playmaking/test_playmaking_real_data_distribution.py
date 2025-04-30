import matplotlib.pyplot as plt
from field_player_rating_system.data.db_connection import get_db_cursor
from field_player_rating_system.calculator.playmaking import calculate_playmaking

ROLE = "poacher"

def test_playmaking_real_data_distribution():
    query = """
        SELECT
            sp.pass_completion_pct,
            sp.passes_completed,
            sp.passes_attempted,
            sp.pass_completion_pct_medium,
            sp.pass_completion_pct_long,
            sp.passes_completed_medium,
            sp.passes_completed_long,
            sp.passes_into_final_third,
            sp.progressive_passes,
            sp.passes_progressive_distance,
            sp.key_passes,
            sp.expected_assists,
            spt.passes_switches,
            sp.crosses_into_penalty_area,
            spt.through_balls,
            tm1.metric_value AS normalized_avg_possession,
            tm2.metric_value AS match_pressure,
            tm3.metric_value AS normalized_team_avg_progressive_passes,
            tm4.metric_value AS normalized_team_offensive_efficiency,
            tm5.metric_value AS normalized_team_difficulty_index,
            spt.passes_blocked
        FROM stats_passing sp
        JOIN stats_pass_types spt ON spt.stats_id = sp.stats_id
        JOIN stats s ON s.stats_id = sp.stats_id
        JOIN players p ON p.player_id = s.player_id
        JOIN teams t ON t.team_id = p.team_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN position_roles pr ON pr.position_id = ppim.position_id
        LEFT JOIN team_metrics tm1 ON tm1.team_id = t.team_id AND tm1.league_id = t.league_id AND tm1.metric_name = 'normalized_avg_possession'
        LEFT JOIN match_metrics tm2 ON tm2.match_id = s.match_id AND tm2.metric_name = 'match_pressure'
        LEFT JOIN team_metrics tm3 ON tm3.team_id = t.team_id AND tm3.league_id = t.league_id AND tm3.metric_name = 'normalized_team_avg_progressive_passes'
        LEFT JOIN team_metrics tm4 ON tm4.team_id = t.team_id AND tm4.league_id = t.league_id AND tm4.metric_name = 'normalized_team_offensive_efficiency'
        LEFT JOIN team_metrics tm5 ON tm5.team_id = t.team_id AND tm5.league_id = t.league_id AND tm5.metric_name = 'normalized_team_difficulty_index'
        WHERE pr.role_id = 39
        LIMIT 5000;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        rows = cursor.fetchall()

    scores = []
    for row in rows:
        stats = {key: row[key] for key in row.keys()}
        score = calculate_playmaking(stats, ROLE)
        scores.append(score)

    plt.figure(figsize=(10, 6))
    plt.hist(scores, bins=20, edgecolor='black', color='skyblue')
    plt.title(f"Playmaking Score Distribution for Role: {ROLE}")
    plt.xlabel("Playmaking Score")
    plt.ylabel("Number of Players")
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.show()
