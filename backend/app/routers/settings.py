from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.auth_deps import get_current_user
from app.deps import get_db
from app.models.models import AdjustmentRule, User
from app.repositories.base import BaseRepository
from app.schemas.schemas import AdjustmentRuleCreate, AdjustmentRuleOut

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("/adjustments", response_model=list[AdjustmentRuleOut])
def list_rules(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, AdjustmentRule).list(user.id)


@router.post("/adjustments", response_model=AdjustmentRuleOut, status_code=status.HTTP_201_CREATED)
def create_rule(payload: AdjustmentRuleCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, AdjustmentRule).create(user.id, payload.model_dump())


@router.put("/adjustments/{rule_id}", response_model=AdjustmentRuleOut)
def update_rule(rule_id: int, payload: AdjustmentRuleCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    repo = BaseRepository(db, AdjustmentRule)
    obj = repo.get(user.id, rule_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Regra não encontrada")
    return repo.update(obj, payload.model_dump())
