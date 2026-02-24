from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.auth_deps import get_current_user
from app.deps import get_db
from app.models.models import Client, User
from app.repositories.base import BaseRepository
from app.schemas.schemas import ClientCreate, ClientOut, ClientUpdate

router = APIRouter(prefix="/clients", tags=["clients"])


@router.get("", response_model=list[ClientOut])
def list_clients(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Client).list(user.id)


@router.post("", response_model=ClientOut, status_code=status.HTTP_201_CREATED)
def create_client(payload: ClientCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Client).create(user.id, payload.model_dump())


@router.get("/{client_id}", response_model=ClientOut)
def get_client(client_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    client = BaseRepository(db, Client).get(user.id, client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    return client


@router.put("/{client_id}", response_model=ClientOut)
def update_client(client_id: int, payload: ClientUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    repo = BaseRepository(db, Client)
    client = repo.get(user.id, client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    return repo.update(client, payload.model_dump())


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(client_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    repo = BaseRepository(db, Client)
    client = repo.get(user.id, client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    repo.delete(client)
