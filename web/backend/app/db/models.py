from datetime import datetime
from sqlalchemy import Column, Date, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class FieldPlayerRatings(Base):
    __tablename__ = "field_player_ratings"

    player_id = Column(Integer, ForeignKey("players.player_id"), primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.role_id"), primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.match_id"), primary_key=True)
    rating = Column(Float)
    defensive_performance = Column(Float)
    offensive_contribution = Column(Float)
    dribbling_and_carrying = Column(Float)
    playmaking = Column(Float)
    reliability = Column(Float)
    discipline = Column(Float)
    created_at = Column(DateTime)

    player = relationship("Players", back_populates="field_ratings")
    role = relationship("Roles", back_populates="field_ratings")
    match = relationship("Matches", back_populates="field_ratings")

class GoalkeeperRatings(Base):
    __tablename__ = "goalkeeper_ratings"

    player_id = Column(Integer, ForeignKey("players.player_id"), primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.role_id"), primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.match_id"), primary_key=True)
    rating = Column(String)
    basic_performance = Column(String)
    out_of_area_actions = Column(String)
    footwork = Column(String)
    reliability = Column(String)
    discipline = Column(String)
    offensive_participation = Column(String)
    created_at = Column(DateTime)

    player = relationship("Players", back_populates="goalkeeper_ratings")
    role = relationship("Roles", back_populates="goalkeeper_ratings")
    match = relationship("Matches", back_populates="goalkeeper_ratings")


class GoalkeeperStats(Base):
    __tablename__ = "goalkeeper_stats"

    goalkeeper_stats_id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey("players.player_id"))
    match_id = Column(Integer, ForeignKey("matches.match_id"))
    minutes_played = Column(Integer)
    gk_shots_on_target_against = Column(Integer)
    gk_goals_against = Column(Integer)
    gk_saves = Column(Integer)
    gk_save_pct = Column(String)
    gk_psxg = Column(String)
    gk_passes_completed_launched = Column(Integer)
    gk_passes_launched = Column(Integer)
    gk_passes_pct_launched = Column(String)
    gk_passes = Column(Integer)
    gk_passes_throws = Column(Integer)
    gk_pct_passes_launched = Column(String)
    gk_passes_length_avg = Column(String)
    gk_goal_kicks = Column(Integer)
    gk_pct_goal_kicks_launched = Column(String)
    gk_goal_kick_length_avg = Column(String)
    gk_crosses = Column(Integer)
    gk_crosses_stopped = Column(Integer)
    gk_crosses_stopped_pct = Column(String)
    gk_def_actions_outside_pen_area = Column(Integer)
    gk_avg_distance_def_actions = Column(String)
    created_at = Column(DateTime)

    player = relationship("Players", back_populates="goalkeeper_stats")
    match = relationship("Matches", back_populates="goalkeeper_stats")

class Leagues(Base):
    __tablename__ = "leagues"

    league_id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    league_code = Column(String)
    country = Column(String)
    image_path = Column(String)

    teams = relationship("Teams", back_populates="league")
    metrics = relationship("LeagueMetrics", back_populates="league")

class LeagueMetrics(Base):
    __tablename__ = "league_metrics"

    metric_id = Column(Integer, primary_key=True, index=True)
    league_id = Column(Integer, ForeignKey("leagues.league_id"))
    metric_name = Column(String)
    metric_value = Column(Float)
    calculated_at = Column(DateTime)

    league = relationship("Leagues", back_populates="metrics")

class Matches(Base):
    __tablename__ = "matches"

    match_id = Column(Integer, primary_key=True, index=True)
    match_code = Column(String)
    home_team_id = Column(Integer, ForeignKey("teams.team_id"))
    away_team_id = Column(Integer, ForeignKey("teams.team_id"))
    match_date = Column(DateTime)
    home_score = Column(Integer)
    away_score = Column(Integer)
    stadium = Column(String)
    created_at = Column(DateTime)
    match_link = Column(String)

    home_team = relationship("Teams", foreign_keys=[home_team_id])
    away_team = relationship("Teams", foreign_keys=[away_team_id])

    metrics = relationship("MatchMetrics", back_populates="match")
    player_metrics = relationship("PlayerMetrics", back_populates="match")
    goalkeeper_stats = relationship("GoalkeeperStats", back_populates="match")
    goalkeeper_ratings = relationship("GoalkeeperRatings", back_populates="match")
    field_ratings = relationship("FieldPlayerRatings", back_populates="match")
    positions_in_match = relationship("PlayerPositionsInMatch", back_populates="match")
    stats = relationship("Stats", back_populates="match")

class Players(Base):
    __tablename__ = "players"

    player_id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.team_id"), primary_key=True, index=True)
    player_code = Column(String)
    first_name = Column(String)
    last_name = Column(String)
    nationality = Column(String)
    birth_date = Column(Date)
    image_path = Column(String)
    created_at = Column(DateTime)

    team = relationship("Teams", back_populates="players")
    metrics = relationship("PlayerMetrics", back_populates="player")
    field_ratings = relationship("FieldPlayerRatings", back_populates="player")
    goalkeeper_ratings = relationship("GoalkeeperRatings", back_populates="player")
    goalkeeper_stats = relationship("GoalkeeperStats", back_populates="player")
    positions_in_match = relationship("PlayerPositionsInMatch", back_populates="player")
    stats = relationship("Stats", back_populates="player") 

class PlayerMetrics(Base):
    __tablename__ = "player_metrics"

    metric_id = Column(Integer, primary_key=True)
    player_id = Column(Integer, ForeignKey("players.player_id"), primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.match_id"), primary_key=True)
    metric_name = Column(String)
    metric_value = Column(String)
    calculated_at = Column(DateTime)

    player = relationship("Players", back_populates="metrics")
    match = relationship("Matches", back_populates="player_metrics")


class PlayerPositionsInMatch(Base):
    __tablename__ = "player_positions_in_match"

    player_id = Column(Integer, ForeignKey("players.player_id"), primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.match_id"), primary_key=True, index=True)
    position_id = Column(Integer, ForeignKey("positions.position_id"), primary_key=True, index=True)

    player = relationship("Players", back_populates="positions_in_match")
    match = relationship("Matches", back_populates="positions_in_match")
    position = relationship("Positions", back_populates="positions_in_match")


class Positions(Base):
    __tablename__ = "positions"

    position_id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    abbreviation = Column(String)
    description = Column(String)
    name_es = Column(String)
    abbreviation_es = Column(String)
    description_es = Column(Text)

    roles = relationship("PositionRoles", back_populates="position")
    positions_in_match = relationship("PlayerPositionsInMatch", back_populates="position")


class PositionRoles(Base):
    __tablename__ = "position_roles"

    position_id = Column(Integer, ForeignKey("positions.position_id"), primary_key=True, index=True)
    role_id = Column(Integer, ForeignKey("roles.role_id"), primary_key=True, index=True)

    position = relationship("Positions", back_populates="roles")
    role = relationship("Roles", back_populates="position_roles")
    

class Roles(Base):
    __tablename__ = "roles"

    role_id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    description = Column(String)
    name_es = Column(String)
    description_es = Column(String)

    field_ratings = relationship("FieldPlayerRatings", back_populates="role")
    goalkeeper_ratings = relationship("GoalkeeperRatings", back_populates="role")
    position_roles = relationship("PositionRoles", back_populates="role")


class Teams(Base):
    __tablename__ = "teams"

    team_id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    league_id = Column(Integer, ForeignKey("leagues.league_id"))
    team_code = Column(String)
    manager = Column(String)
    image_path = Column(String)
    created_at = Column(DateTime)

    league = relationship("Leagues", back_populates="teams")
    metrics = relationship("TeamMetrics", back_populates="team")
    players = relationship("Players", back_populates="team")

class Stats(Base):
    __tablename__ = "stats"

    stats_id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey("players.player_id"))
    match_id = Column(Integer, ForeignKey("matches.match_id"))
    jersey_number = Column(Integer)
    minutes_played = Column(Integer)
    goals = Column(Integer)
    assists = Column(Integer)
    yellow_cards = Column(Integer)
    red_cards = Column(Integer)
    created_at = Column(DateTime)

    player = relationship("Players", back_populates="stats")
    match = relationship("Matches", back_populates="stats")
    passing = relationship("StatsPassing", back_populates="stats", uselist=False)
    pass_types = relationship("StatsPassTypes", back_populates="stats", uselist=False)
    possession = relationship("StatsPossession", back_populates="stats", uselist=False)
    miscellaneous = relationship("StatsMiscellaneous", back_populates="stats", uselist=False)
    summary = relationship("StatsSummary", back_populates="stats", uselist=False)
    defensive = relationship("StatsDefensiveActions", back_populates="stats", uselist=False)


class StatsDefensiveActions(Base):
    __tablename__ = "stats_defensive_actions"

    stats_defensive_actions_id = Column(Integer, primary_key=True, index=True)
    stats_id = Column(Integer, ForeignKey("stats.stats_id"))
    tackles = Column(Integer)
    tackles_won = Column(Integer)
    tackles_def_3rd = Column(Integer)
    tackles_mid_3rd = Column(Integer)
    tackles_att_3rd = Column(Integer)
    challenge_won = Column(Integer)
    challenges = Column(Integer)
    challenge_tackles_pct = Column(Float)
    challenges_lost = Column(Integer)
    blocks = Column(Integer)
    blocked_shots = Column(Integer)
    blocked_passes = Column(Integer)
    interceptions = Column(Integer)
    tackles_interceptions = Column(Integer)
    clearances = Column(Integer)
    errors = Column(Integer)

    stats = relationship("Stats", back_populates="defensive")



class StatsPassing(Base):
    __tablename__ = "stats_passing"

    stats_passing_id = Column(Integer, primary_key=True, index=True)
    stats_id = Column(Integer, ForeignKey("stats.stats_id"))
    pass_completion_pct = Column(Float)
    passes_total_distance = Column(Integer)
    passes_progressive_distance = Column(Integer)
    passes_completed_short = Column(Integer)
    passes_attempted_short = Column(Integer)
    pass_completion_pct_short = Column(Float)
    passes_completed_medium = Column(Integer)
    passes_attempted_medium = Column(Integer)
    pass_completion_pct_medium = Column(Float)
    passes_completed_long = Column(Integer)
    passes_attempted_long = Column(Integer)
    pass_completion_pct_long = Column(Float)
    expected_assisted_goals = Column(Float)
    expected_assists = Column(Float)
    key_passes = Column(Integer)
    passes_into_final_third = Column(Integer)
    passes_into_penalty_area = Column(Integer)
    crosses_into_penalty_area = Column(Integer)
    progressive_passes = Column(Integer)
    passes_completed = Column(Integer)
    passes_attempted = Column(Integer)

    stats = relationship("Stats", back_populates="passing")

class StatsPassTypes(Base):
    __tablename__ = "stats_pass_types"

    stats_pass_types_id = Column(Integer, primary_key=True, index=True)
    stats_id = Column(Integer, ForeignKey("stats.stats_id"))
    passes_live = Column(Integer)
    passes_dead = Column(Integer)
    passes_free_kicks = Column(Integer)
    through_balls = Column(Integer)
    passes_switches = Column(Integer)
    crosses = Column(Integer)
    throw_ins = Column(Integer)
    corner_kicks = Column(Integer)
    corner_kicks_in = Column(Integer)
    corner_kicks_out = Column(Integer)
    corner_kicks_straight = Column(Integer)
    passes_completed = Column(Integer)
    passes_offside = Column(Integer)
    passes_blocked = Column(Integer)

    stats = relationship("Stats", back_populates="pass_types")

class StatsPossession(Base):
    __tablename__ = "stats_possession"

    stats_possession_id = Column(Integer, primary_key=True, index=True)
    stats_id = Column(Integer, ForeignKey("stats.stats_id"))
    touches = Column(Integer)
    touches_def_pen_area = Column(Integer)
    touches_def_3rd = Column(Integer)
    touches_mid_3rd = Column(Integer)
    touches_att_3rd = Column(Integer)
    touches_att_pen_area = Column(Integer)
    touches_live_ball = Column(Integer)
    take_ons_attempted = Column(Integer)
    take_ons_successful = Column(Integer)
    take_ons_successful_pct = Column(Float)
    take_ons_tackled = Column(Integer)
    take_ons_tackled_pct = Column(Float)
    carries = Column(Integer)
    carries_distance = Column(Integer)
    carries_progressive_distance = Column(Integer)
    progressive_carries = Column(Integer)
    carries_into_final_third = Column(Integer)
    carries_into_penalty_area = Column(Integer)
    miscontrols = Column(Integer)
    dispossessed = Column(Integer)
    passes_received = Column(Integer)
    progressive_passes_received = Column(Integer)

    stats = relationship("Stats", back_populates="possession")


class StatsMiscellaneous(Base):
    __tablename__ = "stats_miscellaneous"

    stats_miscellaneous_id = Column(Integer, primary_key=True, index=True)
    stats_id = Column(Integer, ForeignKey("stats.stats_id"))
    cards_yellow_red = Column(Integer)
    fouls_committed = Column(Integer)
    fouls_drawn = Column(Integer)
    offsides = Column(Integer)
    penalty_kicks_won = Column(Integer)
    penalty_kicks_conceded = Column(Integer)
    own_goals = Column(Integer)
    ball_recoveries = Column(Integer)
    aerials_won = Column(Integer)
    aerials_lost = Column(Integer)
    aerials_won_pct = Column(Float)

    stats = relationship("Stats", back_populates="miscellaneous")

class StatsSummary(Base):
    __tablename__ = "stats_summary"

    stats_summary_id = Column(Integer, primary_key=True, index=True)
    stats_id = Column(Integer, ForeignKey("stats.stats_id"))
    penalties_scored = Column(Integer)
    penalties_attempted = Column(Integer)
    shots = Column(Integer)
    shots_on_target = Column(Integer)
    xG = Column(Float)
    npxG = Column(Float)
    shot_creating_actions = Column(Integer)
    goal_creating_actions = Column(Integer)

    stats = relationship("Stats", back_populates="summary")


class TeamMetrics(Base):
    __tablename__ = "team_metrics"

    metric_id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.team_id"), nullable=False)
    league_id = Column(Integer, ForeignKey("leagues.league_id"), nullable=False)
    metric_name = Column(String(50), nullable=False)
    metric_value = Column(Float, nullable=False)
    calculated_at = Column(DateTime, default=datetime.utcnow)

    team = relationship("Teams", back_populates="metrics")
    league = relationship("Leagues")


class MatchMetrics(Base):
    __tablename__ = "match_metrics"

    metric_id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.match_id"))
    metric_name = Column(String)
    metric_value = Column(Float)
    calculated_at = Column(DateTime)

    match = relationship("Matches", back_populates="metrics")
