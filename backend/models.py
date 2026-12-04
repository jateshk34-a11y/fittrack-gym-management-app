from datetime import date, datetime, time
from typing import Optional, List, Literal
from pydantic import AliasChoices, BaseModel, Field

# ==================== Membership Plans ====================
class PlanBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, example="Monthly Standard")
    duration_days: int = Field(..., gt=0, example=30)
    price: float = Field(..., ge=0.0, example=50.0)
    description: Optional[str] = Field(None, example="Full gym and locker access.")
    is_active: bool = Field(default=True)

class PlanCreate(PlanBase):
    pass

class PlanUpdate(BaseModel):
    name: Optional[str] = None
    duration_days: Optional[int] = Field(None, gt=0)
    price: Optional[float] = Field(None, ge=0.0)
    description: Optional[str] = None
    is_active: Optional[bool] = None

class PlanResponse(PlanBase):
    id: str
    created_at: Optional[datetime] = None

# ==================== Trainers ====================
class TrainerBase(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=100, example="Marcus Vance")
    email: str = Field(..., example="marcus.vance@fitzone.com")
    phone: str = Field(..., example="+1-555-0101")
    specialization: str = Field(..., example="Strength & Conditioning")
    is_available: bool = Field(default=True)

class TrainerCreate(TrainerBase):
    pass

class TrainerUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    specialization: Optional[str] = None
    is_available: Optional[bool] = None

class TrainerResponse(TrainerBase):
    id: str
    created_at: Optional[datetime] = None

# ==================== Members ====================
MemberStatusType = Literal['ACTIVE', 'EXPIRING_SOON', 'EXPIRED', 'PENDING']

class MemberBase(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=100, example="Sarah Jenkins")
    email: str = Field(..., example="sarah.j@fitzone.com")
    phone: str = Field(..., example="+1-555-1001")
    address: Optional[str] = Field(None, example="124 Maple St")
    emergency_contact: Optional[str] = Field(None, example="Tom Jenkins (+1-555-9001)")
    join_date: date = Field(default_factory=date.today)
    current_plan_id: Optional[str] = None
    expiry_date: Optional[date] = None
    assigned_trainer_id: Optional[str] = None
    status: MemberStatusType = Field(default="ACTIVE")
    notes: Optional[str] = None

class MemberCreate(MemberBase):
    initial_payment_amount: Optional[float] = None
    initial_payment_method: Optional[Literal['Cash', 'Card', 'UPI', 'Bank Transfer']] = None

class MemberUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None
    current_plan_id: Optional[str] = None
    expiry_date: Optional[date] = None
    assigned_trainer_id: Optional[str] = None
    status: Optional[MemberStatusType] = None
    notes: Optional[str] = None

class MemberResponse(MemberBase):
    id: str
    created_at: Optional[datetime] = None
    plan: Optional[PlanResponse] = Field(default=None, validation_alias=AliasChoices("plan", "membership_plans"))
    trainer: Optional[TrainerResponse] = Field(default=None, validation_alias=AliasChoices("trainer", "trainers"))

# ==================== Payments / Fee Collection ====================
PaymentMethodType = Literal['Cash', 'Card', 'UPI', 'Bank Transfer']
PaymentTypeType = Literal['Enrollment', 'Renewal', 'Personal Training', 'Other']

class PaymentBase(BaseModel):
    member_id: str
    plan_id: Optional[str] = None
    amount: float = Field(..., ge=0.0, example=50.0)
    payment_date: date = Field(default_factory=date.today)
    payment_method: PaymentMethodType = Field(..., example="Card")
    payment_type: PaymentTypeType = Field(default="Renewal")
    receipt_number: Optional[str] = Field(None, example="FZ-REC-2026-005")
    notes: Optional[str] = None

class PaymentCreate(PaymentBase):
    renew_membership: bool = Field(default=True, description="Automatically extends member expiry date based on plan duration")

class PaymentResponse(PaymentBase):
    id: str
    created_at: Optional[datetime] = None
    member: Optional[dict] = Field(default=None, validation_alias=AliasChoices("member", "members"))
    plan: Optional[dict] = Field(default=None, validation_alias=AliasChoices("plan", "membership_plans"))

# ==================== Training Sessions ====================
SessionStatusType = Literal['Scheduled', 'Completed', 'Cancelled', 'No-Show']

class TrainingSessionBase(BaseModel):
    member_id: str
    trainer_id: str
    session_date: date = Field(default_factory=date.today)
    start_time: str = Field(..., example="08:00:00")
    end_time: str = Field(..., example="09:00:00")
    status: SessionStatusType = Field(default="Scheduled")
    topic: Optional[str] = Field(None, example="Deadlift form and core activation")

class TrainingSessionCreate(TrainingSessionBase):
    pass

class TrainingSessionUpdate(BaseModel):
    session_date: Optional[date] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    status: Optional[SessionStatusType] = None
    topic: Optional[str] = None

class TrainingSessionResponse(TrainingSessionBase):
    id: str
    created_at: Optional[datetime] = None
    member: Optional[dict] = Field(default=None, validation_alias=AliasChoices("member", "members"))
    trainer: Optional[dict] = Field(default=None, validation_alias=AliasChoices("trainer", "trainers"))

# ==================== Attendance ====================
class AttendanceCheckInRequest(BaseModel):
    member_id: str
    notes: Optional[str] = None

class AttendanceCheckOutRequest(BaseModel):
    attendance_id: str

class AttendanceResponse(BaseModel):
    id: str
    member_id: str
    check_in_time: datetime
    check_out_time: Optional[datetime] = None
    membership_status_at_checkin: str
    created_at: Optional[datetime] = None
    member: Optional[dict] = None

class CheckInResult(BaseModel):
    access_granted: bool
    status: str
    message: str
    member_name: str
    expiry_date: Optional[date]
    attendance_id: str

# ==================== Dashboard & Analytics ====================
class DashboardStats(BaseModel):
    total_members: int
    active_members: int
    expiring_soon_members: int
    expired_members: int
    today_checkins: int
    total_revenue: float
    recent_payments: List[PaymentResponse]
    upcoming_sessions: List[TrainingSessionResponse]
    expiring_members: List[MemberResponse]

# ==================== Auth ====================
class LoginRequest(BaseModel):
    login_id: str = Field(..., example="FZ-ADMIN-001")
    password: str = Field(..., example="Admin@FitZone2026")
    role: str = Field(..., example="admin")

class LoginResponse(BaseModel):
    token: str
    role: str
    login_id: str
    display_name: str
    linked_id: Optional[str] = None

class NewMemberCredentials(BaseModel):
    login_id: str
    temp_password: str
    display_name: str

# ==================== Analytics Charts ====================
class ChartDataset(BaseModel):
    label: str
    data: List[float]
    backgroundColor: Optional[List[str]] = None
    borderColor: Optional[str] = None

class ChartData(BaseModel):
    labels: List[str]
    datasets: List[dict]

class AnalyticsChartsResponse(BaseModel):
    revenue_by_month: ChartData
    member_status_distribution: ChartData
    daily_attendance_7d: ChartData
    plan_popularity: ChartData
    trainer_session_load: ChartData


# ==================== Upgraded Feature Models ====================
class TrainerWithCredentialsResponse(TrainerResponse):
    credentials: Optional[dict] = None

class MemberProfileUpdate(BaseModel):
    phone: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None
    notes: Optional[str] = None

class SessionBookRequest(BaseModel):
    trainer_id: str
    member_id: str
    session_date: date
    start_time: str
    end_time: str
    topic: Optional[str] = "Personal Training Session"

class SessionStatusUpdate(BaseModel):
    status: Literal['Scheduled', 'Completed', 'Cancelled', 'No-Show']
    notes: Optional[str] = None

class WorkoutExerciseItem(BaseModel):
    day_of_week: str
    exercise_name: str
    category: Optional[str] = "General"
    sets: int = 3
    reps: int = 10
    rest_seconds: int = 60
    order_idx: int = 0

class WorkoutPlanCreate(BaseModel):
    member_id: str
    trainer_id: Optional[str] = None
    title: str
    goal: Optional[str] = None
    notes: Optional[str] = None
    exercises: List[WorkoutExerciseItem] = []

class WorkoutLogCreate(BaseModel):
    exercise_id: Optional[str] = None
    exercise_name: str
    completed_date: Optional[str] = None
    sets_done: int = 3
    reps_done: int = 10

class AvailabilitySlot(BaseModel):
    day_of_week: str
    start_time: str
    end_time: str
    is_active: bool = True

class AvailabilityUpdateRequest(BaseModel):
    slots: List[AvailabilitySlot]

class FitnessGoalCreate(BaseModel):
    goal_text: str
    target_date: Optional[str] = None
    progress_pct: Optional[int] = 0

class SupportTicketCreate(BaseModel):
    member_id: str
    subject: str
    category: str
    message: str

class SupportTicketReply(BaseModel):
    admin_reply: str
    status: Literal['OPEN', 'RESOLVED', 'CLOSED'] = 'RESOLVED'

class AnnouncementCreate(BaseModel):
    trainer_id: str
    title: str
    message: str
    target_type: Optional[str] = 'ALL'

class RenewalRequestCreate(BaseModel):
    plan_id: str
    notes: Optional[str] = None
