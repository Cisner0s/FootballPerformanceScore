from pydantic import BaseModel, field_validator
from datetime import date, datetime
from typing import Optional
from backend.app.schemas.teams import TeamsBase

class PlayersBase(BaseModel):
    player_id: int
    team_id: Optional[int] = None
    player_code: str
    first_name: str
    last_name: str
    nationality: str
    birth_date: Optional[date] = None
    image_path: Optional[str] = None
    created_at: Optional[datetime] = None
    team: TeamsBase

    @field_validator("birth_date", mode="before")
    def clean_birth_date(cls, v):
        if v in ("0000-00-00", None):
            return None
        return v

    model_config = {
        "from_attributes": True
    }

