from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class MatchesBase(BaseModel):
    match_id: int
    match_code: str
    home_team_id: int
    away_team_id: int
    match_date: datetime
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    stadium: Optional[str] = None
    created_at: Optional[datetime] = None
    match_link: Optional[str] = None

    model_config = {
        "from_attributes": True
    }