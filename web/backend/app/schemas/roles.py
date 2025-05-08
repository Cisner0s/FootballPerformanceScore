from pydantic import BaseModel

class RolesBase(BaseModel):
    role_id: int
    name: str
    description: str
    name_es: str
    description_es: str

    model_config = {
        "from_attributes": True
    }