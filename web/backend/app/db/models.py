from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class FieldPlayerRatings(Base):
    __tablename__ = "field_player_ratings"

    player_id = Column(Integer)
    role_id = Column(Integer)
    match_id = Column(Integer)
    rating = Column(Float)
    defensive_performance = Column(Float)
    offensive_contribution = Column(Float)
    dribbling_and_carrying = Column(Float)
    playmaking = Column(Float)
    reliability = Column(Float)
    discipline = Column(Float)
    created_at = Column(DateTime)

class GoalkeeperRatings(Base):
    __tablename__ = "goalkeeper_ratings"

    player_id = Column(Integer)
    role_id = Column(Integer)
    match_id = Column(Integer)
    rating = Column(String)
    basic_performance = Column(String)
    out_of_area_actions = Column(String)
    footwork = Column(String)
    reliability = Column(String)
    discipline = Column(String)
    offensive_participation = Column(String)
    created_at = Column(DateTime)

class GoalkeeperStats(Base):
    __tablename__ = "goalkeeper_stats"

    goalkeeper_stats_id = Column(Integer)
    player_id = Column(Integer)
    match_id = Column(Integer)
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

class Leagues(Base):
    __tablename__ = "leagues"

    league_id = Column(Integer)
    name = Column(String)
    league_code = Column(String)
    country = Column(String)
    image_path = Column(String)

class LeagueMetrics(Base):
    __tablename__ = "league_metrics"

    metric_id = Column(Integer)
    league_id = Column(Integer)
    metric_name = Column(String)
    metric_value = Column(String)
    calculated_at = Column(DateTime)

class Matches(Base):
    __tablename__ = "matches"

    match_id = Column(Integer)
    match_code = Column(String)
    home_team_id = Column(Integer)
    away_team_id = Column(Integer)
    match_date = Column(DateTime)
    home_score = Column(Integer)
    away_score = Column(Integer)
    stadium = Column(String)
    created_at = Column(DateTime)
    match_link = Column(String)

class Players(Base):
    __tablename__ = "players"

    player_id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, primary_key=True, index=True)
    player_code = Column(String)
    first_name = Column(String)
    last_name = Column(String)
    nationality = Column(String)
    birth_date = Column(String)
    image_path = Column(String)
    created_at = Column(DateTime)

class PlayerMetrics(Base):
    __tablename__ = "player_metrics"

    metric_id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, primary_key=True, index=True)
    metric_name = Column(String)
    metric_value = Column(String)
    calculated_at = Column(DateTime)

class PlayerPositionsInMatch(Base):
    __tablename__ = "player_positions_in_match"

    player_id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, primary_key=True, index=True)
    position_id = Column(Integer, primary_key=True, index=True)

class Positions(Base):
    __tablename__ = "positions"

    position_id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    abbreviation = Column(String)
    description = Column(String)
    name_es = Column(String)
    abbreviation_es = Column(String)
    description_es = Column(Text)

class PositionRoles(Base):
    __tablename__ = "position_roles"

    position_id = Column(Integer, primary_key=True, index=True)
    role_id = Column(Integer, primary_key=True, index=True)

class Roles(Base):
    __tablename__ = "roles"

    role_id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    description = Column(String)
    name_es = Column(String)
    description_es = Column(String)

class Teams(Base):
    __tablename__ = "teams"

    team_id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    league_id = Column(Integer, primary_key=True, index=True)
    team_code = Column(String)
    manager = Column(String)
    image_path = Column(String)
    created_at = Column(DateTime)

class Stats(Base):
    __tablename__ = "stats"
    stats_id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer)
    match_id = Column(Integer)
    jersey_number = Column(Integer)
    minutes_played = Column(Integer)
    goals = Column(Integer)
    assists = Column(Integer)
    yellow_cards = Column(Integer)
    red_cards = Column(Integer)
    created_at = Column(DateTime)

class StatsDefensiveActions(Base):
    __tablename__ = "stats_defensive_actions"
    stats_defensive_actions_id = Column(Integer, primary_key=True, index=True)
    stats_id = Column(Integer)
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

class StatsPassing(Base):
    __tablename__ = "stats_passing"
    stats_passing_id = Column(Integer, primary_key=True, index=True)
    stats_id = Column(Integer)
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

class StatsPassTypes(Base):
    __tablename__ = "stats_pass_types"
    stats_pass_types_id = Column(Integer, primary_key=True, index=True)
    stats_id = Column(Integer)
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

class StatsPossession(Base):
    __tablename__ = "stats_possession"
    stats_possession_id = Column(Integer, primary_key=True, index=True)
    stats_id = Column(Integer)
    touches = Column(Integer)
    touches_def_pen_area = Column(Integer)
    touches_def_3rd = Column(Integer)
    touches_mid_3rd = Column(Integer)
    touches_att_3rd = Column(Integer)
    touches_att_pen_area = Column(Integer)
    touches_live_ball = Column(Integer)
    dribbles = Column(Integer)
    dribbles_completed = Column(Integer)
    dribbles_success_pct = Column(Float)
    dribbled_past = Column(Integer)
    nutmegs = Column(Integer)
    carries = Column(Integer)
    carries_total_distance = Column(Integer)
    carries_progressive_distance = Column(Integer)
    progressive_carries = Column(Integer)
    carries_into_final_third = Column(Integer)
    carries_into_penalty_area = Column(Integer)
    miscontrols = Column(Integer)
    dispossessed = Column(Integer)
    pass_targets = Column(Integer)
    passes_received = Column(Integer)
    passes_received_pct = Column(Float)

class StatsMiscellaneous(Base):
    __tablename__ = "stats_miscellaneous"
    stats_miscellaneous_id = Column(Integer, primary_key=True, index=True)
    stats_id = Column(Integer)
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

class StatsSummary(Base):
    __tablename__ = "stats_summary"
    stats_summary_id = Column(Integer, primary_key=True, index=True)
    stats_id = Column(Integer)
    rating = Column(Float)
    created_at = Column(DateTime)

class TeamMetrics(Base):
    __tablename__ = "team_metrics"
    metric_id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer)
    match_id = Column(Integer)
    metric_name = Column(String)
    metric_value = Column(Float)
    calculated_at = Column(DateTime)

class MatchMetrics(Base):
    __tablename__ = "match_metrics"
    metric_id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer)
    metric_name = Column(String)
    metric_value = Column(Float)
    calculated_at = Column(DateTime)

class Ratings(Base):
    __tablename__ = "ratings"
    rating_id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer)
    match_id = Column(Integer)
    final_score = Column(Float)
    created_at = Column(DateTime)

class PlayerPositions(Base):
    __tablename__ = "player_positions"
    player_id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, primary_key=True, index=True)
    position_id = Column(Integer, primary_key=True, index=True)