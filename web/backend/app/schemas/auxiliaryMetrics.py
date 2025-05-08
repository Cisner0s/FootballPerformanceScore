from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class LeagueMetricsBase(BaseModel):
    metric_id: int
    league_id: int
    metric_name: str
    metric_value: Optional[float] = None
    calculated_at: Optional[datetime] = None
    
    model_config = {
        "from_attributes": True
    }

class PlayerMetricsBase(BaseModel):
    metric_id: int
    player_id: int
    match_id: int
    metric_name: str
    metric_value: Optional[float] = None
    calculated_at: Optional[datetime] = None
    
    model_config = {
        "from_attributes": True
    }

class MatchMetricsBase(BaseModel):
    metric_id: int
    match_id: int
    metric_name: str
    metric_value: Optional[float] = None
    calculated_at: Optional[datetime] = None
      
    model_config = {
        "from_attributes": True
    }

class TeamMetricsBase(BaseModel):
    metric_id: int
    team_id: int
    league_id: int
    metric_name: str
    metric_value: Optional[float] = None
    calculated_at: Optional[datetime] = None
    
    model_config = {
        "from_attributes": True
    }
