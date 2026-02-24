import csv
from datetime import date
from io import StringIO

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth_deps import get_current_user
from app.deps import get_db
from app.models.models import Transaction, User
from app.schemas.schemas import DashboardSummary, ReportResponse
from app.services.finance_service import dashboard_summary, report_period

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/dashboard", response_model=DashboardSummary)
def dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return dashboard_summary(db, user.id)


@router.get("/period", response_model=ReportResponse)
def report_by_period(
    start: date = Query(...),
    end: date = Query(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return report_period(db, user.id, start, end)


@router.get("/export/csv")
def export_csv(
    start: date = Query(...),
    end: date = Query(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rows = db.scalars(
        select(Transaction).where(Transaction.user_id == user.id, Transaction.due_date >= start, Transaction.due_date <= end)
    ).all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "tipo", "descricao", "valor", "status", "vencimento"])
    for r in rows:
        writer.writerow([r.id, r.entry_type.value, r.description, float(r.amount), r.status.value, r.due_date.isoformat()])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=financeiro.csv"},
    )
