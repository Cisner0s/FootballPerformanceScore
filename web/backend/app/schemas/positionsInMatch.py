from pydantic import BaseModel

from backend.app.schemas.positions import PositionsBase

class PlayerPositionsInMatchBase(BaseModel):
    player_id: int
    match_id: int
    position_id: int
    position: PositionsBase 

    model_config = {
        "from_attributes": True
    }