import os
import matplotlib.pyplot as plt
from field_player_rating_system.data.db_connection import get_db_cursor

# Diccionario de roles y su ID correspondiente
ROLE_IDS = {
    "central_defender": 3,
    "ball_playing_defender": 4,
    "no_nonsense_center_back": 5,
    "sweeper": 6,
    "full_back": 7,
    "wing_back": 8,
    "inverted_wing_back": 9,
    "no_nonsense_full_back": 10,
    "complete_wing_back": 11,
    "defensive_midfielder": 12,
    "anchor_man": 13,
    "ball_winning_midfielder": 14,
    "deep_lying_playmaker": 15,
    "half_back": 16,
    "regista": 17,
    "roaming_playmaker": 18,
    "segundo_volante": 19,
    "central_midfielder": 20,
    "box_to_box_midfielder": 21,
    "carrilero": 22,
    "mezzala": 23,
    "wide_midfielder": 24,
    "inverted_winger": 25,
    "wide_playmaker": 26,
    "attacking_midfielder": 27,
    "shadow_striker": 28,
    "advanced_playmaker": 29,
    "trequartista": 30,
    "enganche": 31,
    "raumdeuter": 32,
    "winger": 33,
    "inside_forward": 34,
    "defensive_winger": 35,
    "advanced_forward": 36,
    "deep_lying_forward": 37,
    "target_forward": 38,
    "poacher": 39,
    "pressing_forward": 40,
    "false_nine": 41
}

output_dir = "final_score_distributions"
os.makedirs(output_dir, exist_ok=True)

for role, role_id in ROLE_IDS.items():
    print(f"🔄 Processing role: {role}")
    try:
        query = """
            SELECT rating
            FROM field_player_ratings
            WHERE role_id = %s AND rating IS NOT NULL;
        """

        with get_db_cursor() as (cursor, _):
            cursor.execute(query, (role_id,))
            rows = cursor.fetchall()

        scores = [row["rating"] for row in rows if row["rating"] is not None]

        if scores:
            plt.figure(figsize=(10, 6))
            plt.hist(scores, bins=20, edgecolor="black", color="slateblue")
            plt.title(f"Final Normalized Score Distribution for Role: {role.replace('_', ' ').title()}")
            plt.xlabel("Normalized Score")
            plt.ylabel("Number of Players")
            plt.grid(axis="y", linestyle="--", alpha=0.7)
            plt.tight_layout()
            plt.savefig(os.path.join(output_dir, f"{role}_distribution.png"))
            plt.close()
            print(f"✅ Plot saved for role: {role}")
        else:
            print(f"⚠️ No valid ratings found for role: {role}")

    except Exception as e:
        print(f"❌ Error processing role {role}: {e}")
