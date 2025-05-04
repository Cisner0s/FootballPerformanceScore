import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import urllib.request
import io
import mysql.connector
from contextlib import contextmanager
import logging

# Logging configuration
logger = logging.getLogger("FieldPlayerScoreViewer")
logger.setLevel(logging.DEBUG)
handler = logging.FileHandler("field_player_score_viewer.log", mode='w')
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

# Image cache to avoid repeated downloads
image_cache = {}

def fetch_player_image(url):
    if url in image_cache:
        return image_cache[url]
    try:
        with urllib.request.urlopen(url) as u:
            raw_data = u.read()
        image = Image.open(io.BytesIO(raw_data)).resize((50, 50))
        photo = ImageTk.PhotoImage(image)
        image_cache[url] = photo
        return photo
    except Exception as e:
        logger.warning(f"Failed to load image from {url}: {e}")
        return None

# Database connection setup
def connect_to_db():
    logger.debug("Connecting to MySQL database...")
    return mysql.connector.connect(
        host="localhost",
        user="root",
        database="football_performance_score_database"
    )

@contextmanager
def get_db_cursor():
    conn = connect_to_db()
    cursor = conn.cursor(dictionary=True)
    try:
        yield cursor
    finally:
        cursor.close()
        conn.close()

# Data access functions

def get_leagues():
    logger.debug("Fetching leagues...")
    with get_db_cursor() as cursor:
        cursor.execute("SELECT league_id, name FROM leagues ORDER BY name")
        return cursor.fetchall()

def get_teams(league_id):
    logger.debug(f"Fetching teams for league_id={league_id}...")
    with get_db_cursor() as cursor:
        cursor.execute("SELECT team_id, name FROM teams WHERE league_id = %s ORDER BY name", (league_id,))
        return cursor.fetchall()

def get_matches_for_team(team_id):
    logger.debug(f"Fetching matches for team_id={team_id}...")
    with get_db_cursor() as cursor:
        cursor.execute("""
            SELECT m.match_id, m.home_team_id, m.away_team_id, m.home_score, m.away_score, m.match_date,
                   t1.name AS home_name, t2.name AS away_name
            FROM matches m
            JOIN teams t1 ON m.home_team_id = t1.team_id
            JOIN teams t2 ON m.away_team_id = t2.team_id
            WHERE m.home_team_id = %s OR m.away_team_id = %s
            ORDER BY m.match_date DESC
        """, (team_id, team_id))
        return cursor.fetchall()

def get_players_for_team(team_id):
    logger.debug(f"Fetching players for team_id={team_id}...")
    with get_db_cursor() as cursor:
        cursor.execute("""
            SELECT DISTINCT p.player_id, CONCAT(p.first_name, ' ', IFNULL(p.last_name, '')) AS name
            FROM players p
            JOIN field_player_ratings fpr ON fpr.player_id = p.player_id
            WHERE p.team_id = %s
            ORDER BY name
        """, (team_id,))
        return cursor.fetchall()

def get_ratings_for_match(match_id):
    logger.debug(f"Fetching ratings for match_id={match_id}...")
    with get_db_cursor() as cursor:
        cursor.execute("""
            SELECT fpr.*, p.first_name, p.last_name, p.image_path,
                   (SELECT r.name FROM roles r WHERE r.role_id = fpr.role_id) AS role_name,
                   (SELECT pos.name FROM positions pos
                    JOIN player_positions_in_match ppim ON ppim.position_id = pos.position_id
                    WHERE ppim.player_id = fpr.player_id AND ppim.match_id = fpr.match_id
                    LIMIT 1) AS position_name
            FROM field_player_ratings fpr
            JOIN players p ON p.player_id = fpr.player_id
            WHERE fpr.match_id = %s
        """, (match_id,))
        return cursor.fetchall()

def get_ratings_for_player(player_id):
    logger.debug(f"Fetching ratings for player_id={player_id}...")
    with get_db_cursor() as cursor:
        cursor.execute("""
            SELECT fpr.*, m.home_score, m.away_score, m.match_date,
                   t1.name AS home_name, t2.name AS away_name,
                   p.first_name, p.last_name, p.image_path,
                   (SELECT r.name FROM roles r WHERE r.role_id = fpr.role_id) AS role_name,
                   (SELECT pos.name FROM positions pos
                    JOIN player_positions_in_match ppim ON ppim.position_id = pos.position_id
                    WHERE ppim.player_id = fpr.player_id AND ppim.match_id = fpr.match_id
                    LIMIT 1) AS position_name
            FROM field_player_ratings fpr
            JOIN matches m ON m.match_id = fpr.match_id
            JOIN teams t1 ON m.home_team_id = t1.team_id
            JOIN teams t2 ON m.away_team_id = t2.team_id
            JOIN players p ON p.player_id = fpr.player_id
            WHERE fpr.player_id = %s
            ORDER BY m.match_date DESC
        """, (player_id,))
        return cursor.fetchall()

# Extend GUI methods to show new data
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Field Player Score Viewer")
        self.geometry("1100x700")
        self.stack = []
        self.main_menu()

    def main_menu(self):
        self.clear()
        label = tk.Label(self, text="Select view mode:", font=(None, 14))
        label.pack(pady=10)
        tk.Button(self, text="By Match", command=self.view_by_match).pack(pady=5)
        tk.Button(self, text="By Player", command=self.view_by_player).pack(pady=5)

    def view_by_match(self):
        self.stack = []
        self.list_view(get_leagues(), key='name', title='Select League', callback=self.select_league_match)

    def view_by_player(self):
        self.stack = []
        self.list_view(get_leagues(), key='name', title='Select League', callback=self.select_league_player)

    def list_view(self, items, key, title, callback):
        self.clear()
        tk.Label(self, text=title, font=(None, 12)).pack(pady=5)
        frame = tk.Frame(self)
        frame.pack(fill=tk.BOTH, expand=1)
        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        lst = tk.Listbox(frame, yscrollcommand=scrollbar.set)
        for item in items:
            lst.insert(tk.END, item[key])
        lst.pack(side=tk.LEFT, fill=tk.BOTH, expand=1)
        scrollbar.config(command=lst.yview)
        lst.bind('<Double-Button-1>', lambda e: callback(items[lst.curselection()[0]]))
        tk.Button(self, text="Back", command=self.go_back).pack(pady=5)
        self.stack.append((items, key, title, callback))

    def go_back(self):
        self.stack.pop()
        if not self.stack:
            self.main_menu()
        else:
            items, key, title, callback = self.stack.pop()
            self.list_view(items, key, title, callback)

    def select_league_match(self, league):
        teams = get_teams(league['league_id'])
        self.list_view(teams, 'name', f"League: {league['name']} - Select Team", self.select_team_match)

    def select_team_match(self, team):
        matches = get_matches_for_team(team['team_id'])
        for m in matches:
            m['label'] = f"{m['home_name']} {m['home_score']}-{m['away_score']} {m['away_name']} {m['match_date'].strftime('%d/%m/%y')}"
        self.list_view(matches, 'label', f"Team: {team['name']} - Select Match", self.select_match)

    def select_match(self, match):
        ratings = get_ratings_for_match(match['match_id'])
        self.show_rating_details(match, ratings)

    def select_league_player(self, league):
        teams = get_teams(league['league_id'])
        self.list_view(teams, 'name', f"League: {league['name']} - Select Team", self.select_team_player)

    def select_team_player(self, team):
        players = get_players_for_team(team['team_id'])
        self.list_view(players, 'name', f"Team: {team['name']} - Select Player", self.select_player)

    def select_player(self, player):
        ratings = get_ratings_for_player(player['player_id'])
        self.show_player_history(player, ratings)

    def show_rating_details(self, match, ratings):
        self.clear()
        tk.Label(self, text=f"{match['label']}", font=(None, 14)).pack(pady=5)
        frame = tk.Frame(self)
        frame.pack(fill=tk.BOTH, expand=1)
        self.render_table_with_images(frame, ratings, mode="match")
        tk.Button(self, text="Back", command=self.view_by_match).pack(pady=5)

    def show_player_history(self, player, ratings):
        self.clear()
        tk.Label(self, text=f"{player['name']}", font=(None, 14)).pack(pady=5)
        frame = tk.Frame(self)
        frame.pack(fill=tk.BOTH, expand=1)
        self.render_table_with_images(frame, ratings, mode="player")
        tk.Button(self, text="Back", command=self.view_by_player).pack(pady=5)

    def render_table_with_images(self, parent, data, mode):
        self.image_label = tk.Label(self)
        self.image_label.pack(pady=5)
        back_button = tk.Button(self, text="Back", command=self.go_back)
        back_button.pack(pady=5)
        columns = ["Player", "Role", "Position", "Defensive", "Offensive", "Playmaking", "Dribbling", "Reliability", "Discipline", "Rating"]
        tree = ttk.Treeview(parent, columns=columns, show='headings', height=20)
        for col in columns:
            tree.heading(col, text=col)
            if col == "Image":
                tree.column(col, width=60, anchor='center')
            else:
                tree.column(col, width=100, anchor='center')

        tree.pack(fill=tk.BOTH, expand=1)

        def on_row_select(event):
            selected_item = tree.selection()
            if selected_item:
                index = tree.index(selected_item[0])
                record = data[index]
                image_url = record.get('image_path')
                if image_url:
                    img = fetch_player_image(image_url)
                    if img:
                        self.image_label.config(image=img)
                        self.image_label.image = img

        tree.bind('<Double-1>', on_row_select)

        for r in data:
            name = f"{r['first_name']} {r['last_name']}"
            role = r['role_name']
            position = r['position_name']
            values = [name, role, position] + [round(r[k], 2) for k in [
                'defensive_performance', 'offensive_contribution', 'playmaking',
                'dribbling_and_carrying', 'reliability', 'discipline', 'rating']]

            tree.insert('', tk.END, values=values)

        return tree

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

if __name__ == '__main__':
    App().mainloop()
