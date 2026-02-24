from collections import defaultdict
from datetime import date, timedelta

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.models.models import (
    AdjustmentRule,
    EntryType,
    Expense,
    Notification,
    PaymentStatus,
    Session as TherapySession,
    Transaction,
)


def create_notification(db: Session, user_id: int, title: str, message: str, kind: str):
    notification = Notification(user_id=user_id, title=title, message=message, kind=kind)
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def generate_notifications(db: Session, user_id: int):
    today = date.today()
    overdue_items = db.scalars(
        select(Transaction).where(
            Transaction.user_id == user_id,
            Transaction.status == PaymentStatus.PENDENTE,
            Transaction.due_date < today,
        )
    ).all()
    for item in overdue_items:
        create_notification(
            db,
            user_id,
            "Pagamento em atraso",
            f"Lançamento #{item.id} está em atraso desde {item.due_date}",
            "overdue_payment",
        )

    recurring_due = db.scalars(
        select(Expense).where(
            Expense.user_id == user_id,
            Expense.is_recurring.is_(True),
            Expense.next_due_date <= today + timedelta(days=5),
        )
    ).all()
    for expense in recurring_due:
        create_notification(
            db,
            user_id,
            "Despesa recorrente próxima",
            f"{expense.description} vence em {expense.next_due_date}",
            "recurring_expense",
        )

    rules = db.scalars(select(AdjustmentRule).where(AdjustmentRule.user_id == user_id)).all()
    for rule in rules:
        if not rule.last_applied_at or (today - rule.last_applied_at).days >= 365:
            create_notification(
                db,
                user_id,
                "Reajuste anual pendente",
                f"Regra {rule.adjustment_type.value}: sugerido aplicar reajuste de {rule.value}",
                "yearly_adjustment",
            )


def dashboard_summary(db: Session, user_id: int):
    month_start = date.today().replace(day=1)
    income = db.scalar(
        select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.user_id == user_id,
            Transaction.entry_type == EntryType.ENTRADA,
            Transaction.due_date >= month_start,
        )
    )
    expense = db.scalar(
        select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.user_id == user_id,
            Transaction.entry_type == EntryType.SAIDA,
            Transaction.due_date >= month_start,
        )
    )
    upcoming = db.scalar(
        select(func.count(TherapySession.id)).where(
            TherapySession.user_id == user_id,
            TherapySession.scheduled_at >= func.now(),
        )
    )
    overdue = db.scalar(
        select(func.count(Transaction.id)).where(
            Transaction.user_id == user_id,
            Transaction.status == PaymentStatus.ATRASADO,
        )
    )
    pending_adjustments = db.scalar(
        select(func.count(AdjustmentRule.id)).where(
            AdjustmentRule.user_id == user_id,
            and_(
                AdjustmentRule.last_applied_at.is_(None)
                | (AdjustmentRule.last_applied_at < date.today() - timedelta(days=365))
            ),
        )
    )
    return {
        "month_income": float(income or 0),
        "month_expense": float(expense or 0),
        "month_profit": float((income or 0) - (expense or 0)),
        "upcoming_sessions": int(upcoming or 0),
        "overdue_count": int(overdue or 0),
        "pending_adjustments": int(pending_adjustments or 0),
    }


def report_period(db: Session, user_id: int, start: date, end: date):
    rows = db.scalars(
        select(Transaction).where(Transaction.user_id == user_id, Transaction.due_date >= start, Transaction.due_date <= end)
    ).all()
    income = sum(float(r.amount) for r in rows if r.entry_type == EntryType.ENTRADA)
    expense = sum(float(r.amount) for r in rows if r.entry_type == EntryType.SAIDA)

    by_origin = defaultdict(float)
    by_cat = defaultdict(float)
    for r in rows:
        key = r.entry_type.value
        by_origin[key] += float(r.amount)
        cat_key = str(r.category_id) if r.category_id else "SEM_CATEGORIA"
        by_cat[cat_key] += float(r.amount)

    return {
        "period_start": start,
        "period_end": end,
        "income_total": income,
        "expense_total": expense,
        "profit_total": income - expense,
        "by_origin": dict(by_origin),
        "by_expense_category": dict(by_cat),
    }
