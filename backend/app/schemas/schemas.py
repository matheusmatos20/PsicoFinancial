from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.models import AdjustmentType, ContractRuleType, EntryType, PaymentMethod, PaymentStatus, RevenueType


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class RefreshRequest(BaseModel):
    refresh_token: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str

    model_config = ConfigDict(from_attributes=True)


class ClientBase(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    notes: Optional[str] = None
    default_session_value: float = 0


class ClientCreate(ClientBase):
    pass


class ClientUpdate(ClientBase):
    pass


class ClientOut(ClientBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ClinicBase(BaseModel):
    name: str
    contact_name: Optional[str] = None


class ClinicCreate(ClinicBase):
    pass


class ClinicOut(ClinicBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ContractBase(BaseModel):
    clinic_id: int
    rule_type: ContractRuleType
    fixed_value: Optional[float] = None
    percent_value: Optional[float] = None
    active: bool = True


class ContractCreate(ContractBase):
    pass


class ContractOut(ContractBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class PlanBase(BaseModel):
    client_id: int
    name: str
    monthly_value: float
    sessions_included: Optional[int] = None
    unlimited_sessions: bool = False
    starts_at: date
    ends_at: Optional[date] = None


class PlanCreate(PlanBase):
    pass


class PlanOut(PlanBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class SessionBase(BaseModel):
    client_id: int
    plan_id: Optional[int] = None
    contract_id: Optional[int] = None
    revenue_type: RevenueType = RevenueType.PARTICULAR
    scheduled_at: datetime
    duration_minutes: int = 50
    value: float = 0
    status: PaymentStatus = PaymentStatus.PENDENTE
    payment_method: Optional[PaymentMethod] = None
    notes: Optional[str] = None


class SessionCreate(SessionBase):
    pass


class SessionUpdate(SessionBase):
    pass


class SessionOut(SessionBase):
    id: int
    google_event_id: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class TransactionBase(BaseModel):
    client_id: Optional[int] = None
    session_id: Optional[int] = None
    entry_type: EntryType
    description: str
    amount: float
    status: PaymentStatus = PaymentStatus.PENDENTE
    payment_method: Optional[PaymentMethod] = None
    due_date: date
    paid_date: Optional[date] = None
    category_id: Optional[int] = None


class TransactionCreate(TransactionBase):
    pass


class TransactionOut(TransactionBase):
    id: int
    receipt_path: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ExpenseBase(BaseModel):
    description: str
    amount: float
    category_id: Optional[int] = None
    is_recurring: bool = False
    recurrence_day: Optional[int] = None
    next_due_date: date
    status: PaymentStatus = PaymentStatus.PENDENTE


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseOut(ExpenseBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class CategoryCreate(BaseModel):
    name: str
    kind: str = "expense"


class CategoryOut(CategoryCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class AdjustmentRuleCreate(BaseModel):
    adjustment_type: AdjustmentType
    value: float
    applies_globally: bool = True
    client_id: Optional[int] = None
    contract_id: Optional[int] = None


class AdjustmentRuleOut(AdjustmentRuleCreate):
    id: int
    last_applied_at: Optional[date] = None

    model_config = ConfigDict(from_attributes=True)


class NotificationOut(BaseModel):
    id: int
    title: str
    message: str
    kind: str
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DashboardSummary(BaseModel):
    month_income: float
    month_expense: float
    month_profit: float
    upcoming_sessions: int
    overdue_count: int
    pending_adjustments: int


class ReportResponse(BaseModel):
    period_start: date
    period_end: date
    income_total: float
    expense_total: float
    profit_total: float
    by_origin: dict
    by_expense_category: dict


class GoogleConnectResponse(BaseModel):
    authorization_url: str


class GoogleCalendarSettings(BaseModel):
    calendar_id: str
