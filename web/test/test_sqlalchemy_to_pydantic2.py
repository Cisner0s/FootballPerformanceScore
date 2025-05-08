import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.db.database import SessionLocal
from backend.app.db.models import (
    Players,
    Matches,
    Stats,
    GoalkeeperStats,
    FieldPlayerRatings,
    GoalkeeperRatings,
    Teams,
    Leagues,
    TeamMetrics,
    MatchMetrics,
    PlayerMetrics,
)
from backend.app.schemas.players import PlayersBase
from backend.app.schemas.matches import MatchesBase
from backend.app.schemas.stats import StatsBase, StatsSummaryBase
from web.backend.app.schemas.goalkeeper_stats import GoalkeeperStatsBase
from backend.app.schemas.ratings import FieldPlayerRatingsBase, GoalkeeperRatingsBase
from backend.app.schemas.teams import TeamsBase
from backend.app.schemas.leagues import LeaguesBase
from web.backend.app.schemas.auxiliary_metrics import TeamMetricsBase, MatchMetricsBase, PlayerMetricsBase


def test_deep_conversion():
    session = SessionLocal()

    player = session.query(Players).first()
    assert player
    pyd_player = PlayersBase.model_validate(player)
    print("✅ Player:", pyd_player.first_name)

    if player.team:
        pyd_team = TeamsBase.model_validate(player.team)
        print("✅ Team:", pyd_team.name)
        if player.team.league:
            pyd_league = LeaguesBase.model_validate(player.team.league)
            print("✅ League:", pyd_league.name)

    stats = session.query(Stats).filter_by(player_id=player.player_id).first()
    if stats:
        pyd_stats = StatsBase.model_validate(stats)
        print("✅ Stats: match", pyd_stats.match_id)

        if stats.summary:
            pyd_summary = StatsSummaryBase.model_validate(stats.summary)
            print("✅ StatsSummary:", pyd_summary.xG)

    match = session.query(Matches).first()
    if match:
        pyd_match = MatchesBase.model_validate(match)
        print("✅ Match:", pyd_match.stadium)

    gk_stats = session.query(GoalkeeperStats).filter_by(player_id=player.player_id).first()
    if gk_stats:
        pyd_gk_stats = GoalkeeperStatsBase.model_validate(gk_stats)
        print("✅ GoalkeeperStats: saves =", pyd_gk_stats.gk_saves)

    fp_rating = session.query(FieldPlayerRatings).filter_by(player_id=player.player_id).first()
    if fp_rating:
        pyd_fp_rating = FieldPlayerRatingsBase.model_validate(fp_rating)
        print("✅ FieldPlayerRating:", pyd_fp_rating.rating)
        if fp_rating.role:
            print("  ↪️ Rol:", fp_rating.role.name)

    gk_rating = session.query(GoalkeeperRatings).filter_by(player_id=player.player_id).first()
    if gk_rating:
        pyd_gk_rating = GoalkeeperRatingsBase.model_validate(gk_rating)
        print("✅ GoalkeeperRating:", pyd_gk_rating.rating)
        if gk_rating.role:
            print("  ↪️ Rol:", gk_rating.role.name)

    tm = session.query(TeamMetrics).filter_by(team_id=player.team_id).first()
    if tm:
        pyd_tm = TeamMetricsBase.model_validate(tm)
        print("✅ TeamMetric:", pyd_tm.metric_name)

    mm = session.query(MatchMetrics).first()
    if mm:
        pyd_mm = MatchMetricsBase.model_validate(mm)
        print("✅ MatchMetric:", pyd_mm.metric_name)

    pm = session.query(PlayerMetrics).filter_by(player_id=player.player_id).first()
    if pm:
        pyd_pm = PlayerMetricsBase.model_validate(pm)
        print("✅ PlayerMetric:", pyd_pm.metric_name)

    session.close()


if __name__ == "__main__":
    test_deep_conversion()
