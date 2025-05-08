from pydantic import BaseModel

class PositionRolesBase(BaseModel):
    position_id: int
    role_id: int
    
    model_config = {
        "from_attributes": True
    }