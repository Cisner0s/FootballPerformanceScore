from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class TeamsBase(BaseModel):
    team_id: int
    name: str
    league_id: int
    team_code: str
    manager: Optional[str] = None
    image_path: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {
        "from_attributes": True
    }
