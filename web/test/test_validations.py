from backend.app.db.database import SessionLocal
from backend.app.db.models import Players, PlayerPositionsInMatch, Matches, TeamMetrics, Stats, GoalkeeperRatings, FieldPlayerRatings

def test_data_integrity():
    session = SessionLocal()

    print("\n🔎 Validando integridad de datos...")

    # Validar jugadores con equipo y liga
    players = session.query(Players).all()
    for player in players:
        assert player.team is not None, f"Jugador {player.player_id} no tiene equipo asignado"
        assert player.team.league is not None, f"Equipo {player.team_id} del jugador {player.player_id} no tiene liga asignada"

    # Validar relaciones en PlayerPositionsInMatch
    ppm_list = session.query(PlayerPositionsInMatch).all()
    for ppm in ppm_list:
        assert ppm.position is not None, f"Relación ppm sin posición válida: player_id={ppm.player_id}, match_id={ppm.match_id}"

    # Validar métricas esperadas por partido
    matches = session.query(Matches).all()
    expected_metrics = {
        "match_intensity", "match_pressure", "normalized_match_intensity", "total_match_actions"
    }
    for match in matches:
        found_metrics = {m.metric_name for m in match.metrics}
        missing = expected_metrics - found_metrics
        assert not missing, f"Faltan métricas {missing} en el partido {match.match_id}"

    # Validar que todos los objetos Stats tengan subcomponentes válidos
    stats = session.query(Stats).all()
    for stat in stats:
        assert stat.summary is not None, f"Stat sin summary: player_id={stat.player_id}, match_id={stat.match_id}"
        assert stat.passing is not None, f"Stat sin passing: player_id={stat.player_id}, match_id={stat.match_id}"
        assert stat.possession is not None, f"Stat sin possession: player_id={stat.player_id}, match_id={stat.match_id}"
        assert stat.defensive is not None, f"Stat sin defensive: player_id={stat.player_id}, match_id={stat.match_id}"

    # Validar que TeamMetrics tenga relación con equipo y liga
    team_metrics = session.query(TeamMetrics).all()
    for tm in team_metrics:
        assert tm.team is not None, f"TeamMetrics sin equipo: id={tm.metric_id}"
        assert tm.league is not None, f"TeamMetrics sin liga: id={tm.metric_id}"

    # Validar ratings con rol y partido
    gk_ratings = session.query(GoalkeeperRatings).all()
    for rating in gk_ratings:
        assert rating.role is not None, f"Rating de portero sin rol: player_id={rating.player_id}, match_id={rating.match_id}"
        assert rating.match_id is not None, f"Rating de portero sin partido asignado: player_id={rating.player_id}"

    fp_ratings = session.query(FieldPlayerRatings).all()
    for rating in fp_ratings:
        assert rating.role is not None, f"Rating de jugador sin rol: player_id={rating.player_id}, match_id={rating.match_id}"
        assert rating.match_id is not None, f"Rating de jugador sin partido asignado: player_id={rating.player_id}"

    print("✅ Validación completada con éxito.")
    session.close()

if __name__ == "__main__":
    test_data_integrity()
