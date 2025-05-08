from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from backend.app.db.database import SessionLocal
from backend.app.db.models import Roles, PositionRoles
from backend.app.schemas.roles import RolesBase

router = APIRouter()

# ───── Dependency ─────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ───── Todos los roles ─────
@router.get(
    "/",
    response_model=List[RolesBase],
    summary="Get All Roles",
    description="Devuelve todos los roles disponibles que pueden asignarse a jugadores."
)
def get_all_roles(db: Session = Depends(get_db)):
    return db.query(Roles).order_by(Roles.name).all()

# ───── Rol por ID ─────
@router.get(
    "/{role_id}",
    response_model=RolesBase,
    summary="Get Role By ID",
    description="Devuelve la información de un rol específico identificado por su ID."
)
def get_role_by_id(role_id: int, db: Session = Depends(get_db)):
    role = db.query(Roles).filter(Roles.role_id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found.")
    return role

# ───── Roles válidos por posición ─────
@router.get(
    "/by_position/{position_id}",
    response_model=List[RolesBase],
    summary="Get Roles By Position",
    description="Devuelve todos los roles que se pueden asignar a jugadores cuando juegan en una posición específica."
)
def get_roles_by_position(position_id: int, db: Session = Depends(get_db)):
    roles = db.query(Roles).join(PositionRoles).filter(PositionRoles.position_id == position_id).all()
    if not roles:
        raise HTTPException(status_code=404, detail="No roles found for this position.")
    return roles
