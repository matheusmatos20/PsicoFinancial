from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.auth_deps import get_current_user
from app.deps import get_db
from app.models.models import Expense, User
from app.repositories.base import BaseRepository
from app.schemas.schemas import ExpenseCreate, ExpenseOut

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.get("", response_model=list[ExpenseOut])
def list_expenses(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Expense).list(user.id)


@router.post("", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
def create_expense(payload: ExpenseCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Expense).create(user.id, payload.model_dump())


@router.put("/{expense_id}", response_model=ExpenseOut)
def update_expense(expense_id: int, payload: ExpenseCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    repo = BaseRepository(db, Expense)
    obj = repo.get(user.id, expense_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    return repo.update(obj, payload.model_dump())


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(expense_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    repo = BaseRepository(db, Expense)
    obj = repo.get(user.id, expense_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    repo.delete(obj)
