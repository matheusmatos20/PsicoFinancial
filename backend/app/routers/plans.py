from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.auth_deps import get_current_user
from app.deps import get_db
from app.models.models import Plan, User
from app.repositories.base import BaseRepository
from app.schemas.schemas import PlanCreate, PlanOut

router = APIRouter(prefix="/plans", tags=["plans"])


@router.get("", response_model=list[PlanOut])
def list_plans(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Plan).list(user.id)


@router.post("", response_model=PlanOut, status_code=status.HTTP_201_CREATED)
def create_plan(payload: PlanCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Plan).create(user.id, payload.model_dump())


@router.put("/{plan_id}", response_model=PlanOut)
def update_plan(plan_id: int, payload: PlanCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    repo = BaseRepository(db, Plan)
    obj = repo.get(user.id, plan_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Plano não encontrado")
    return repo.update(obj, payload.model_dump())


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_plan(plan_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    repo = BaseRepository(db, Plan)
    obj = repo.get(user.id, plan_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Plano não encontrado")
    repo.delete(obj)
