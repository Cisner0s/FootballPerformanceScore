from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class GoalkeeperStatsBase(BaseModel):
    goalkeeper_stats_id: int
    player_id: int
    match_id: int
    minutes_played: Optional[int] = None
    gk_shots_on_target_against: Optional[int] = None
    gk_goals_against: Optional[int] = None
    gk_saves: Optional[int] = None
    gk_save_pct: Optional[float] = None
    gk_psxg: Optional[float] = None
    gk_passes_completed_launched: Optional[int] = None
    gk_passes_launched: Optional[int] = None
    gk_passes_pct_launched: Optional[float] = None
    gk_passes: Optional[int] = None
    gk_passes_throws: Optional[int] = None
    gk_pct_passes_launched: Optional[float] = None
    gk_passes_length_avg: Optional[float] = None
    gk_goal_kicks: Optional[int] = None
    gk_pct_goal_kicks_launched: Optional[float] = None
    gk_goal_kick_length_avg: Optional[float] = None
    gk_crosses: Optional[int] = None
    gk_crosses_stopped: Optional[int] = None
    gk_crosses_stopped_pct: Optional[float] = None
    gk_def_actions_outside_pen_area: Optional[int] = None
    gk_avg_distance_def_actions: Optional[float] = None
    created_at: Optional[datetime] = None

    model_config = {
        "from_attributes": True
    }
