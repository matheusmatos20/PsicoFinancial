from typing import Any

from sqlalchemy import Select, select
from sqlalchemy.orm import Session


class BaseRepository:
    def __init__(self, db: Session, model: Any):
        self.db = db
        self.model = model

    def query_for_user(self, user_id: int) -> Select:
        return select(self.model).where(self.model.user_id == user_id)

    def list(self, user_id: int):
        return self.db.scalars(self.query_for_user(user_id)).all()

    def get(self, user_id: int, obj_id: int):
        return self.db.scalar(self.query_for_user(user_id).where(self.model.id == obj_id))

    def create(self, user_id: int, payload: dict):
        obj = self.model(**payload, user_id=user_id)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj, payload: dict):
        for key, value in payload.items():
            setattr(obj, key, value)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, obj):
        self.db.delete(obj)
        self.db.commit()
