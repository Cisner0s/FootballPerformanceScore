from pydantic import BaseModel

class LeaguesBase(BaseModel):
    league_id: int
    name: str
    league_code: str
    country: str
    image_path: str

    model_config = {
        "from_attributes": True
    }