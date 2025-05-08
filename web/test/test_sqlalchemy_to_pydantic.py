import sys
sys.path.append("..")

from backend.app.db.database import SessionLocal
from backend.app.db.models import (
    Players, Teams, Leagues, Matches,
    Stats, GoalkeeperStats
)
from backend.app.schemas.players import PlayersBase
from backend.app.schemas.teams import TeamsBase
from backend.app.schemas.leagues import LeaguesBase
from backend.app.schemas.matches import MatchesBase
from backend.app.schemas.stats import StatsBase
from web.backend.app.schemas.goalkeeper_stats import GoalkeeperStatsBase

def test_sqlalchemy_to_pydantic():
    session = SessionLocal()

    # Test Players
    player = session.query(Players).first()
    assert player is not None, "No se encontró ningún jugador"
    pydantic_player = PlayersBase.model_validate(player)
    assert pydantic_player.player_id == player.player_id
    print("✅ Player convertido correctamente:", pydantic_player.first_name)

    # Test Teams
    if player.team:
        team = player.team
        pydantic_team = TeamsBase.model_validate(team)
        assert pydantic_team.team_id == team.team_id
        print("✅ Team convertido correctamente:", pydantic_team.name)

    # Test Leagues
    if player.team and player.team.league:
        league = player.team.league
        pydantic_league = LeaguesBase.model_validate(league)
        assert pydantic_league.league_id == league.league_id
        print("✅ League convertido correctamente:", pydantic_league.name)

    # Test Matches
    match = session.query(Matches).first()
    assert match is not None, "No se encontró ningún partido"
    pydantic_match = MatchesBase.model_validate(match)
    assert pydantic_match.match_id == match.match_id
    print("✅ Match convertido correctamente:", pydantic_match.stadium)

    # Test Stats
    stat = session.query(Stats).first()
    assert stat is not None, "No se encontró ninguna estadística"
    pydantic_stat = StatsBase.model_validate(stat)
    assert pydantic_stat.stats_id == stat.stats_id
    print("✅ Stats convertido correctamente:", pydantic_stat.minutes_played)

    # Test GoalkeeperStats
    gk = session.query(GoalkeeperStats).first()
    if gk:
        pydantic_gk = GoalkeeperStatsBase.model_validate(gk)
        assert pydantic_gk.goalkeeper_stats_id == gk.goalkeeper_stats_id
        print("✅ GoalkeeperStats convertido correctamente:", pydantic_gk.gk_saves)

    session.close()

if __name__ == "__main__":
    test_sqlalchemy_to_pydantic()
