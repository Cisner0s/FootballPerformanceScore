from backend.app.db.database import SessionLocal
from backend.app.db.models import (
    PlayerPositionsInMatch,
    Players,
    Matches,
    FieldPlayerRatings,
    GoalkeeperRatings,
    Stats,
    TeamMetrics
)

def test_relations():
    session = SessionLocal()

    print("\n🧪 Testing Players and Stats...")
    player = session.query(Players).first()
    if player:
        print(f"Jugador: {player.first_name} {player.last_name}")
        if player.team:
            print(f" - Equipo: {player.team.name}")
            if player.team.league:
                print(f"   - Liga: {player.team.league.name}")
        else:
            print(" - Sin equipo")

        print(f" - Total Stats: {len(player.stats)}")
        for stat in player.stats:
            print(f"   - Partido {stat.match_id} | Goles: {stat.goals} | Minutos: {stat.minutes_played}")

            positions = session.query(PlayerPositionsInMatch).filter_by(player_id=stat.player_id, match_id=stat.match_id).all()
            for pos in positions:
                print(f"     ↪️ Jugó como: {pos.position.name if pos.position else 'posición desconocida'}")

            if stat.summary:
                print(f"     ↪️ xG: {stat.summary.xG} | npxG: {stat.summary.npxG}")
                print(f"     ↪️ SCA: {stat.summary.shot_creating_actions} | GCA: {stat.summary.goal_creating_actions}")
                print(f"     ↪️ Penales marcados: {stat.summary.penalties_scored} / {stat.summary.penalties_attempted}")

            if stat.passing:
                print(f"     ↪️ Pases completados: {stat.passing.passes_completed}")
                print(f"     ↪️ Precisión de pase: {stat.passing.pass_completion_pct}%")

            if stat.possession:
                print(f"     ↪️ Conducciones: {stat.possession.carries}")
                print(f"     ↪️ 1vs1 intentados: {stat.possession.take_ons_attempted}")
                print(f"     ↪️ Éxito 1vs1: {stat.possession.take_ons_successful_pct}%")

            if stat.defensive:
                print(f"     ↪️ Intercepciones: {stat.defensive.interceptions}")
                print(f"     ↪️ Entradas: {stat.defensive.tackles}")
                print(f"     ↪️ Bloqueos: {stat.defensive.blocks}")
                print(f"     ↪️ Despejes: {stat.defensive.clearances}")
    else:
        print("❌ No se encontró ningún jugador.")

    print("\n🧪 Testing Matches and Metrics...")
    match = session.query(Matches).first()
    if match:
        print(f"Partido ID: {match.match_id} en {match.stadium}")
        print(f" - Local: {match.home_team.name if match.home_team else '¿?'} vs Visitante: {match.away_team.name if match.away_team else '¿?'}")

        print(" - Métricas por partido:")
        for metric in match.metrics:
            print(f"   - {metric.metric_name} = {metric.metric_value}")

        print(" - Posiciones de jugadores en el partido:")
        for pos in match.positions_in_match:
            print(f"   - Jugador {pos.player_id} jugó como {pos.position.name if pos.position else 'desconocido'}")

        print(" - Métricas por equipo (desde home_team):")
        if match.home_team:
            for tm in match.home_team.metrics:
                print(f"   - {match.home_team.name}: {tm.metric_name} = {tm.metric_value}")

        print(" - Métricas por equipo (desde away_team):")
        if match.away_team:
            for tm in match.away_team.metrics:
                print(f"   - {match.away_team.name}: {tm.metric_name} = {tm.metric_value}")
    else:
        print("❌ No se encontró ningún partido.")

    print("\n🧪 Testing Goalkeeper Ratings...")
    gk_rating = session.query(GoalkeeperRatings).first()
    if gk_rating:
        print(f"Portero ID: {gk_rating.player_id} | Rating: {gk_rating.rating}")
        print(f" - Rol: {gk_rating.role.name if gk_rating.role else 'sin rol'}")
        print(f" - Partido: {gk_rating.match_id}")
    else:
        print("❌ No se encontró ningún rating de portero.")

    print("\n🧪 Testing Field Player Ratings...")
    fp_rating = session.query(FieldPlayerRatings).first()
    if fp_rating:
        print(f"Jugador ID: {fp_rating.player_id} | Rating: {fp_rating.rating}")
        print(f" - Rol: {fp_rating.role.name if fp_rating.role else 'sin rol'}")
        print(f" - Partido: {fp_rating.match_id}")
    else:
        print("❌ No se encontró ningún rating de jugador de campo.")

    session.close()

if __name__ == "__main__":
    test_relations()
