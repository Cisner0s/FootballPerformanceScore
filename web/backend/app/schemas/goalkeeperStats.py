from pydantic import BaseModel
from datetime import datetime

class GoalkeeperStatsBase(BaseModel):
    goalkeeper_stats_id: int
    player_id: int
    match_id: int
    minutes_played: int
    gk_shots_on_target_against: int
    gk_goals_against: int
    gk_saves: int
    gk_save_pct: float
    gk_psxg: float
    gk_passes_completed_launched: int
    gk_passes_launched: int
    gk_passes_pct_launched: float
    gk_passes: int
    gk_passes_throws: int
    gk_pct_passes_launched: float
    gk_passes_length_avg: float
    gk_goal_kicks: int
    gk_pct_goal_kicks_launched: float
    gk_goal_kick_length_avg: float
    gk_crosses: int
    gk_crosses_stopped: int
    gk_crosses_stopped_pct: float
    gk_def_actions_outside_pen_area: int
    gk_avg_distance_def_actions: float
    created_at: datetime
