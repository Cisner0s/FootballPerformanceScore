from pydantic import BaseModel

class PositionRolesBase(BaseModel):
    position_id: int
    role_id: int