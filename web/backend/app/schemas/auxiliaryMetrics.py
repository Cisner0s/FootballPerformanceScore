from pydantic import BaseModel
from datetime import datetime

class LeagueMetricsBase(BaseModel):
    metric_id: int
    league_id: int
    metric_name: str
    metric_value: float
    calculated_at: datetime

class PlayerMetricsBase(BaseModel):
    metric_id: int
    player_id: int
    match_id: int
    metric_name: str
    metric_value: float
    calculated_at: datetime

class MatchMetricsBase(BaseModel):
    metric_id: int
    match_id: int
    metric_name: str
    metric_value: float
    calculated_at: datetime

class TeamMetricsBase(BaseModel):
    metric_id: int
    team_id: int
    match_id: int
    metric_name: str
    metric_value: float
    calculated_at: datetime