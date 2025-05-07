from pydantic import BaseModel
from datetime import datetime

class PlayersBase(BaseModel):
    player_id: int
    team_id: int
    player_code: str
    first_name: str
    last_name: str
    nationality: str
    birth_date: str
    image_path: str
    created_at: datetime

