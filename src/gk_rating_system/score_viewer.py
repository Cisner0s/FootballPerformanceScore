import tkinter as tk
from tkinter import ttk
import mysql.connector
from contextlib import contextmanager
from datetime import datetime

# Database connection setup
def connect_to_db():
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

# Data access functions (unchanged)
def get_leagues():
    with get_db_cursor() as cursor:
        cursor.execute("SELECT league_id, name FROM leagues ORDER BY name")
        return cursor.fetchall()

def get_teams(league_id):
    with get_db_cursor() as cursor:
        cursor.execute("SELECT team_id, name FROM teams WHERE league_id = %s ORDER BY name", (league_id,))
        return cursor.fetchall()

def get_matches_for_team(team_id):
    sql = ("SELECT m.match_id, m.home_team_id, m.away_team_id, m.home_score, m.away_score, m.match_date, "
           "t1.name AS home_name, t2.name AS away_name "
           "FROM matches m "
           "JOIN teams t1 ON m.home_team_id = t1.team_id "
           "JOIN teams t2 ON m.away_team_id = t2.team_id "
           "WHERE m.home_team_id = %s OR m.away_team_id = %s "
           "ORDER BY m.match_date DESC")
    with get_db_cursor() as cursor:
        cursor.execute(sql, (team_id, team_id))
        return cursor.fetchall()

def get_players_for_team(team_id):
    """
    Returns only players in the given team who have at least one goalkeeper_rating record.
    """
    with get_db_cursor() as cursor:
        cursor.execute(
            "SELECT DISTINCT p.player_id, CONCAT(p.first_name, ' ', p.last_name) AS name"
            " FROM players p"
            " JOIN goalkeeper_ratings gr ON p.player_id = gr.player_id"
            " WHERE p.team_id = %s"
            " ORDER BY p.last_name",
            (team_id,)
        )
        return cursor.fetchall()

def get_ratings_for_match(match_id):
    sql = ("SELECT gr.player_id, p.first_name, p.last_name, gr.role_id, gr.basic_performance, gr.out_of_area_actions, "
           "gr.footwork, gr.reliability, gr.discipline, gr.offensive_participation, gr.rating "
           "FROM goalkeeper_ratings gr "
           "JOIN players p ON gr.player_id = p.player_id "
           "WHERE gr.match_id = %s")
    with get_db_cursor() as cursor:
        cursor.execute(sql, (match_id,))
        return cursor.fetchall()

def get_ratings_for_player(player_id):
    sql = ("SELECT m.match_id, t1.name AS home_name, t2.name AS away_name, m.home_score, m.away_score, m.match_date, gr.role_id, "
           "gr.basic_performance, gr.out_of_area_actions, gr.footwork, gr.reliability, gr.discipline, gr.offensive_participation, gr.rating "
           "FROM goalkeeper_ratings gr "
           "JOIN matches m ON gr.match_id = m.match_id "
           "JOIN teams t1 ON m.home_team_id = t1.team_id "
           "JOIN teams t2 ON m.away_team_id = t2.team_id "
           "WHERE gr.player_id = %s "
           "ORDER BY m.match_date DESC")
    with get_db_cursor() as cursor:
        cursor.execute(sql, (player_id,))
        return cursor.fetchall()

# GUI Application
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Goalkeeper Score Viewer")
        self.geometry("800x600")
        self.stack = []  # navigation stack
        self.main_menu()

    def main_menu(self):
        self.clear()
        label = tk.Label(self, text="Select view mode:", font=(None, 14))
        label.pack(pady=10)
        btn1 = tk.Button(self, text="By Match", command=self.view_by_match)
        btn2 = tk.Button(self, text="By Player", command=self.view_by_player)
        btn1.pack(pady=5)
        btn2.pack(pady=5)

    def view_by_match(self):
        self.stack = []
        self.list_view(get_leagues(), key='name', title='Select League', callback=self.select_league_match)

    def view_by_player(self):
        self.stack = []
        self.list_view(get_leagues(), key='name', title='Select League', callback=self.select_league_player)

    def list_view(self, items, key, title, callback):
        self.clear()
        header = tk.Label(self, text=title, font=(None, 12))
        header.pack(pady=5)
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
        btn_back = tk.Button(self, text="Back", command=self.go_back)
        btn_back.pack(pady=5)
        self.stack.append((items, key, title, callback))

    def go_back(self):
        self.stack.pop()
        if not self.stack:
            self.main_menu()
        else:
            items, key, title, callback = self.stack.pop()
            self.list_view(items, key, title, callback)

    # Match flow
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

    # Player flow
    def select_league_player(self, league):
        teams = get_teams(league['league_id'])
        self.list_view(teams, 'name', f"League: {league['name']} - Select Team", self.select_team_player)

    def select_team_player(self, team):
        players = get_players_for_team(team['team_id'])
        self.list_view(players, 'name', f"Team: {team['name']} - Select Player", self.select_player)

    def select_player(self, player):
        ratings = get_ratings_for_player(player['player_id'])
        self.show_player_history(player, ratings)

    # Detail screens
    def show_rating_details(self, match, ratings):
        self.clear()
        header = tk.Label(self, text=f"{match['label']}", font=(None, 14))
        header.pack(pady=5)
        frame = tk.Frame(self)
        frame.pack(fill=tk.BOTH, expand=1)
        cols = ['Player', 'Role', 'Basic', 'OutArea', 'Footwork', 'Reliability', 'Discipline', 'Offensive', 'Rating']
        tree = ttk.Treeview(frame, columns=cols, show='headings')
        vsb = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
        hsb = ttk.Scrollbar(frame, orient='horizontal', command=tree.xview)
        tree.configure(yscroll=vsb.set, xscroll=hsb.set)
        vsb.pack(side='right', fill='y')
        hsb.pack(side='bottom', fill='x')
        tree.pack(fill=tk.BOTH, expand=1)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=100, anchor='center')
        for r in ratings:
            role = 'Goalkeeper' if r['role_id']==1 else 'Sweeper Keeper'
            player = f"{r['first_name']} {r['last_name']}"
            values = [player, role] + [round(r[k],2) for k in [
                'basic_performance','out_of_area_actions','footwork','reliability','discipline','offensive_participation','rating'
            ]]
            tree.insert('', tk.END, values=values)
        btn_back = tk.Button(self, text="Back", command=self.view_by_match)
        btn_back.pack(pady=5)

    def show_player_history(self, player, ratings):
        self.clear()
        header = tk.Label(self, text=f"{player['name']}", font=(None, 14))
        header.pack(pady=5)
        frame = tk.Frame(self)
        frame.pack(fill=tk.BOTH, expand=1)
        cols = ['Match', 'Role'] + ['Basic', 'OutArea', 'Footwork', 'Reliability', 'Discipline', 'Offensive', 'Rating']
        tree = ttk.Treeview(frame, columns=cols, show='headings')
        vsb = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
        hsb = ttk.Scrollbar(frame, orient='horizontal', command=tree.xview)
        tree.configure(yscroll=vsb.set, xscroll=hsb.set)
        vsb.pack(side='right', fill='y')
        hsb.pack(side='bottom', fill='x')
        tree.pack(fill=tk.BOTH, expand=1)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=100, anchor='center')
        for r in ratings:
            match_label = f"{r['home_name']} {r['home_score']}-{r['away_score']} {r['away_name']} {r['match_date'].strftime('%d/%m/%y')}"
            role = 'Goalkeeper' if r['role_id']==1 else 'Sweeper Keeper'
            values = [match_label, role] + [round(r[k],2) for k in [
                'basic_performance','out_of_area_actions','footwork','reliability','discipline','offensive_participation','rating'
            ]]
            tree.insert('', tk.END, values=values)
        btn_back = tk.Button(self, text="Back", command=self.view_by_player)
        btn_back.pack(pady=5)

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

if __name__ == '__main__':
    App().mainloop()
