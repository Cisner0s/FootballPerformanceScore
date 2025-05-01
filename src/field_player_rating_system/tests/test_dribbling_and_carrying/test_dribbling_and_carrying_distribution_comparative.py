import matplotlib.pyplot as plt
from field_player_rating_system.data.db_connection import get_db_cursor
from field_player_rating_system.calculator.dribbling_and_carrying import calculate_dribbling_and_carrying

# Roles to evaluate
ROLES = {
    27: "attacking_midfielder",
    33: "winger",
    39: "poacher",
    3: "central_defender",
    12: "defensive_midfielder"
}

# Store scores per role
scores_by_role = {role_name: [] for role_name in ROLES.values()}

# Execute one query per role_id
for role_id, role_name in ROLES.items():
    query = f"""
        SELECT
            sp.take_ons_attempted,
            sp.take_ons_successful,
            sp.take_ons_successful_pct,
            sp.take_ons_tackled,
            sp.take_ons_tackled_pct,
            sp.carries,
            sp.carries_progressive_distance,
            sp.progressive_carries,
            sp.carries_into_final_third,
            sp.carries_into_penalty_area,
            sp.miscontrols,
            sp.dispossessed,
            sp.passes_received,
            sp.progressive_passes_received,
            pm1.metric_value AS offensive_dependency,
            pm2.metric_value AS normalized_team_offensive_efficiency
        FROM stats_possession sp
        JOIN stats s ON s.stats_id = sp.stats_id
        JOIN player_positions_in_match ppim ON ppim.player_id = s.player_id AND ppim.match_id = s.match_id
        JOIN position_roles pr ON pr.position_id = ppim.position_id
        LEFT JOIN player_metrics pm1 ON pm1.player_id = s.player_id AND pm1.match_id = s.match_id AND pm1.metric_name = 'offensive_dependency'
        LEFT JOIN player_metrics pm2 ON pm2.player_id = s.player_id AND pm2.match_id = s.match_id AND pm2.metric_name = 'normalized_team_offensive_efficiency'
        WHERE pr.role_id = {role_id}
        LIMIT 5000;
    """

    with get_db_cursor() as (cursor, _):
        cursor.execute(query)
        rows = cursor.fetchall()

    for row in rows:
        stats = {key: row[key] for key in row.keys()}
        score = calculate_dribbling_and_carrying(stats, role_name)
        scores_by_role[role_name].append(score)

# Plot all distributions
plt.figure(figsize=(12, 7))
for role_name, scores in scores_by_role.items():
    plt.hist(scores, bins=20, alpha=0.5, label=role_name)

plt.title("Dribbling and Carrying Score Distribution by Role")
plt.xlabel("Score")
plt.ylabel("Number of Players")
plt.legend()
plt.grid(True, linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()
