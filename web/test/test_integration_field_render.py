import requests

BASE_URL = "http://localhost:8000"
MATCH_ID = 1  # cambia por un ID válido

def get_render_data(match_id):
    r = requests.get(f"{BASE_URL}/matches/{match_id}/render-data")
    r.raise_for_status()
    return r.json()

def main():
    print(f"📋 Obteniendo datos desde /matches/{MATCH_ID}/render-data...\n")

    data = get_render_data(MATCH_ID)

    home = data["home_team"]
    away = data["away_team"]
    print(f"🏟 {home['name']} vs {away['name']} – Resultado: {home['score']} - {away['score']}")
    print(f"📅 Fecha: {data['date']}")
    print(f"📌 Estadio: {data['stadium']}")

    print(f"\n🔷 JUGADORES\n")
    for player in data["players"]:
        name = player["name"]
        team = home["name"] if player["team_id"] == home["team_id"] else away["name"]
        print(f"  👤 {name} ({team})")
        print(f"     → Tipo: {player['type']}")
        print(f"     → Rol: {player['role_name']}")
        print(f"     → Rating: {player['rating']}")
        print(f"     → Posiciones: {player['positions']}\n")

if __name__ == "__main__":
    main()
