from datetime import date, datetime

from app.core.database import Base, SessionLocal, engine
from app.core.security import get_password_hash
from app.models.models import Category, Client, EntryType, PaymentStatus, Transaction, User


def run_seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    user = db.query(User).filter(User.email == "demo@psicofinancial.com").first()
    if not user:
        user = User(
            email="demo@psicofinancial.com",
            hashed_password=get_password_hash("123456"),
            full_name="Psicólogo Demo",
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    categories = [
        ("Aluguel", "expense"),
        ("Internet", "expense"),
        ("Particular", "income"),
        ("Clinica", "income"),
    ]
    for name, kind in categories:
        exists = db.query(Category).filter(Category.user_id == user.id, Category.name == name).first()
        if not exists:
            db.add(Category(user_id=user.id, name=name, kind=kind))
    db.commit()

    client = db.query(Client).filter(Client.user_id == user.id, Client.name == "Cliente Exemplo").first()
    if not client:
        client = Client(user_id=user.id, name="Cliente Exemplo", default_session_value=180)
        db.add(client)
        db.commit()
        db.refresh(client)

    tx_exists = db.query(Transaction).filter(Transaction.user_id == user.id).first()
    if not tx_exists:
        db.add(
            Transaction(
                user_id=user.id,
                client_id=client.id,
                entry_type=EntryType.ENTRADA,
                description="Sessão particular",
                amount=180,
                status=PaymentStatus.PAGO,
                due_date=date.today(),
                paid_date=date.today(),
            )
        )
        db.add(
            Transaction(
                user_id=user.id,
                entry_type=EntryType.SAIDA,
                description="Internet",
                amount=120,
                status=PaymentStatus.PENDENTE,
                due_date=date.today(),
            )
        )
        db.commit()

    db.close()
    print("Seed finalizado. Usuário: demo@psicofinancial.com / senha: 123456")


if __name__ == "__main__":
    run_seed()
