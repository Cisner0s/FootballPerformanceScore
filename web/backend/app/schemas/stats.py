from typing import Optional
from pydantic import BaseModel
from datetime import datetime

class StatsBase(BaseModel):
    stats_id: int
    player_id: int
    match_id: int
    jersey_number: Optional[int] = None
    minutes_played: Optional[int] = None
    goals: Optional[int] = None
    assists: Optional[int] = None
    yellow_cards: Optional[int] = None
    red_cards: Optional[int] = None
    created_at: Optional[datetime] = None

    model_config = {
        "from_attributes": True
    }

class StatsDefensiveActionsBase(BaseModel):
    stats_defensive_actions_id: int
    stats_id: int
    tackles: Optional[int] = None
    tackles_won: Optional[int] = None
    tackles_def_3rd: Optional[int] = None
    tackles_mid_3rd: Optional[int] = None
    tackles_att_3rd: Optional[int] = None
    challenge_won: Optional[int] = None
    challenges: Optional[int] = None
    challenge_tackles_pct: Optional[float] = None
    challenges_lost: Optional[int] = None
    blocks: Optional[int] = None
    blocked_shots: Optional[int] = None
    blocked_passes: Optional[int] = None
    interceptions: Optional[int] = None
    tackles_interceptions: Optional[int] = None
    clearances: Optional[int] = None
    errors: Optional[int] = None

    model_config = {
        "from_attributes": True
    }

class StatsMiscellaneousBase(BaseModel):
    stats_miscellaneous_id: int
    stats_id: int
    cards_yellow_red: Optional[int] = None
    fouls_committed: Optional[int] = None
    fouls_drawn: Optional[int] = None
    offsides: Optional[int] = None
    penalty_kicks_won: Optional[int] = None
    penalty_kicks_conceded: Optional[int] = None
    own_goals: Optional[int] = None
    ball_recoveries: Optional[int] = None
    aerials_won: Optional[int] = None
    aerials_lost: Optional[int] = None
    aerials_won_pct: Optional[float] = None

    model_config = {
        "from_attributes": True
    }

class StatsPassingBase(BaseModel):
    stats_passing_id: int
    stats_id: int
    pass_completion_pct: Optional[float] = None
    passes_total_distance: Optional[int] = None
    passes_progressive_distance: Optional[int] = None
    passes_completed_short: Optional[int] = None
    passes_attempted_short: Optional[int] = None
    pass_completion_pct_short: Optional[float] = None
    passes_completed_medium: Optional[int] = None
    passes_attempted_medium: Optional[int] = None
    pass_completion_pct_medium: Optional[float] = None
    passes_completed_long: Optional[int] = None
    passes_attempted_long: Optional[int] = None
    pass_completion_pct_long: Optional[float] = None
    expected_assisted_goals: Optional[float] = None
    expected_assists: Optional[float] = None
    key_passes: Optional[int] = None
    passes_into_final_third: Optional[int] = None
    passes_into_penalty_area: Optional[int] = None
    crosses_into_penalty_area: Optional[int] = None
    progressive_passes: Optional[int] = None
    passes_completed: Optional[int] = None
    passes_attempted: Optional[int] = None

    model_config = {
        "from_attributes": True
    }

class StatsPassTypesBase(BaseModel):
    stats_pass_types_id: int
    stats_id: int
    passes_live: Optional[int] = None
    passes_dead: Optional[int] = None
    passes_free_kicks: Optional[int] = None
    through_balls: Optional[int] = None
    passes_switches: Optional[int] = None
    crosses: Optional[int] = None
    throw_ins: Optional[int] = None
    corner_kicks: Optional[int] = None
    corner_kicks_in: Optional[int] = None
    corner_kicks_out: Optional[int] = None
    corner_kicks_straight: Optional[int] = None
    passes_completed: Optional[int] = None
    passes_offside: Optional[int] = None
    passes_blocked: Optional[int] = None

    model_config = {
        "from_attributes": True
    }

class StatsPossessionBase(BaseModel):
    stats_possession_id: int
    stats_id: int
    touches: Optional[int] = None
    touches_def_pen_area: Optional[int] = None
    touches_def_3rd: Optional[int] = None
    touches_mid_3rd: Optional[int] = None
    touches_att_3rd: Optional[int] = None
    touches_att_pen_area: Optional[int] = None
    touches_live_ball: Optional[int] = None
    dribbles: Optional[int] = None
    dribbles_completed: Optional[int] = None
    dribbles_success_pct: Optional[float] = None
    dribbled_past: Optional[int] = None
    nutmegs: Optional[int] = None
    carries: Optional[int] = None
    carries_total_distance: Optional[int] = None
    carries_progressive_distance: Optional[int] = None
    progressive_carries: Optional[int] = None
    carries_into_final_third: Optional[int] = None
    carries_into_penalty_area: Optional[int] = None
    miscontrols: Optional[int] = None
    dispossessed: Optional[int] = None
    pass_targets: Optional[int] = None
    passes_received: Optional[int] = None
    passes_received_pct: Optional[float] = None

    model_config = {
        "from_attributes": True
    }

class StatsSummaryBase(BaseModel):
    stats_summary_id: int
    stats_id: int
    penalties_scored: Optional[int] = None
    penalties_attempted: Optional[int] = None
    shots: Optional[int] = None
    shots_on_target: Optional[int] = None
    xG: Optional[float] = None
    npxG: Optional[float] = None
    shot_creating_actions: Optional[int] = None
    goal_creating_actions: Optional[int] = None
    created_at: Optional[datetime] = None

    model_config = {
        "from_attributes": True
    }

