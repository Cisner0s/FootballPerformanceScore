import matplotlib.pyplot as plt
import mysql.connector

# Connect to the database
def fetch_all_ratings():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        database="football_performance_score_database"
    )
    cursor = conn.cursor()
    cursor.execute("SELECT rating FROM field_player_ratings WHERE rating IS NOT NULL")
    ratings = [row[0] for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return ratings

# Generate and save the plot
ratings = fetch_all_ratings()
plt.figure(figsize=(10, 6))
plt.hist(ratings, bins=20, edgecolor='black', color='dodgerblue')
plt.title("Distribution of All Field Player Ratings")
plt.xlabel("Rating")
plt.ylabel("Number of Players")
plt.grid(True, linestyle='--', alpha=0.7)
plt.tight_layout()
plt.savefig("field_player_ratings_distribution.png")
plt.close()

"field_player_ratings_distribution.png"
