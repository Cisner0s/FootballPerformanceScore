from pydantic import BaseModel

class PositionsBase(BaseModel):
    position_id: int
    name: str
    abbreviation: str
    description: str
    name_es: str
    abbreviation_es: str
    description_es: str

    model_config = {
        "from_attributes": True
    }