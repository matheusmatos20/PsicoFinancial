from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.auth_deps import get_current_user
from app.deps import get_db
from app.models.models import Clinic, Contract, User
from app.repositories.base import BaseRepository
from app.schemas.schemas import ClinicCreate, ClinicOut, ContractCreate, ContractOut

clinics_router = APIRouter(prefix="/clinics", tags=["clinics"])
contracts_router = APIRouter(prefix="/contracts", tags=["contracts"])


@clinics_router.get("", response_model=list[ClinicOut])
def list_clinics(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Clinic).list(user.id)


@clinics_router.post("", response_model=ClinicOut, status_code=status.HTTP_201_CREATED)
def create_clinic(payload: ClinicCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Clinic).create(user.id, payload.model_dump())


@contracts_router.get("", response_model=list[ContractOut])
def list_contracts(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Contract).list(user.id)


@contracts_router.post("", response_model=ContractOut, status_code=status.HTTP_201_CREATED)
def create_contract(payload: ContractCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Contract).create(user.id, payload.model_dump())


@contracts_router.put("/{contract_id}", response_model=ContractOut)
def update_contract(contract_id: int, payload: ContractCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    repo = BaseRepository(db, Contract)
    obj = repo.get(user.id, contract_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Contrato não encontrado")
    return repo.update(obj, payload.model_dump())


@contracts_router.delete("/{contract_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contract(contract_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    repo = BaseRepository(db, Contract)
    obj = repo.get(user.id, contract_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Contrato não encontrado")
    repo.delete(obj)
