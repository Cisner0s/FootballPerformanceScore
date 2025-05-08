from pydantic import BaseModel
from datetime import datetime

class FieldPlayerRatingsBase(BaseModel):
    player_id: int
    role_id: int
    match_id: int
    rating: float
    defensive_performance: float
    offensive_contribution: float
    dribbling_and_carrying: float
    playmaking: float
    reliability: float
    discipline: float
    created_at: datetime

    model_config = {
        "from_attributes": True
    }

class GoalkeeperRatingsBase(BaseModel):
    player_id: int
    role_id: int
    match_id: int
    rating: str
    basic_performance: str
    out_of_area_actions: str
    footwork: str
    reliability: str
    discipline: str
    offensive_participation: str
    created_at: datetime

    model_config = {
        "from_attributes": True
    }