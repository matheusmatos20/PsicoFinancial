from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth_deps import get_current_user
from app.deps import get_db
from app.models.models import Category, User
from app.repositories.base import BaseRepository
from app.schemas.schemas import CategoryCreate, CategoryOut

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Category).list(user.id)


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Category).create(user.id, payload.model_dump())


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    repo = BaseRepository(db, Category)
    obj = repo.get(user.id, category_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Categoria não encontrada")
    repo.delete(obj)
