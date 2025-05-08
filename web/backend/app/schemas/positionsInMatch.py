from pydantic import BaseModel

class PlayerPositionsInMatchBase(BaseModel):
    player_id: int
    match_id: int
    position_id: int

    model_config = {
        "from_attributes": True
    }