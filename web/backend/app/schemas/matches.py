from pydantic import BaseModel
from datetime import datetime

class MatchesBase(BaseModel):
    match_id: int
    match_code: str
    home_team_id: int
    away_team_id: int
    match_date: datetime
    home_score: int
    away_score: int
    stadium: str
    created_at: datetime
    match_link: str