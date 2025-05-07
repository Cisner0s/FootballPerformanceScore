from pydantic import BaseModel
from datetime import datetime

class TeamsBase(BaseModel):
    team_id: int
    name: str
    league_id: int
    team_code: str
    manager: str
    image_path: str
    created_at: datetime