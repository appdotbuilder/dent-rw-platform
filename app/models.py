from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime, date, time
from typing import Optional, List, Dict, Any
from enum import Enum
from decimal import Decimal


# Enums for various choice fields
class UserRole(str, Enum):
    PATIENT = "patient"
    DENTIST = "dentist"
    ADMIN = "admin"


class AppointmentStatus(str, Enum):
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked_in"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"


class PaymentMethod(str, Enum):
    MOBILE_MONEY = "mobile_money"
    CARD = "card"
    CASH = "cash"


class NotificationType(str, Enum):
    APPOINTMENT_REMINDER = "appointment_reminder"
    APPOINTMENT_CONFIRMATION = "appointment_confirmation"
    TREATMENT_FOLLOW_UP = "treatment_follow_up"
    BULK_MESSAGE = "bulk_message"
    PROMOTIONAL = "promotional"


class NotificationChannel(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    IN_APP = "in_app"


class MobileMoneyProvider(str, Enum):
    MTN = "mtn"
    AIRTEL = "airtel"


# Base User model with role-based access
class User(SQLModel, table=True):
    __tablename__ = "users"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    email: Optional[str] = Field(default=None, unique=True, max_length=255)
    phone: Optional[str] = Field(default=None, unique=True, max_length=20)
    password_hash: Optional[str] = Field(default=None, max_length=255)  # For email/password login
    role: UserRole = Field(default=UserRole.PATIENT)
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)

    # Profile information
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    date_of_birth: Optional[date] = Field(default=None)
    gender: Optional[str] = Field(default=None, max_length=10)
    profile_image: Optional[str] = Field(default=None, max_length=500)

    # Contact information
    address: Optional[str] = Field(default=None, max_length=500)
    city: Optional[str] = Field(default=None, max_length=100)
    district: Optional[str] = Field(default=None, max_length=100)  # Rwanda districts
    postal_code: Optional[str] = Field(default=None, max_length=10)
    emergency_contact_name: Optional[str] = Field(default=None, max_length=100)
    emergency_contact_phone: Optional[str] = Field(default=None, max_length=20)

    # Preferences
    preferred_language: str = Field(default="en", max_length=5)  # en, rw (Kinyarwanda)
    preferred_theme: str = Field(default="light", max_length=10)  # light, dark
    notification_preferences: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))

    # Social login information
    google_id: Optional[str] = Field(default=None, max_length=100, unique=True)
    facebook_id: Optional[str] = Field(default=None, max_length=100, unique=True)

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = Field(default=None)

    # Relationships
    patient_profile: Optional["PatientProfile"] = Relationship(back_populates="user")
    dentist_profile: Optional["DentistProfile"] = Relationship(back_populates="user")
    patient_appointments: List["Appointment"] = Relationship(
        back_populates="patient", sa_relationship_kwargs={"foreign_keys": "[Appointment.patient_id]"}
    )
    notifications: List["Notification"] = Relationship(back_populates="user")
    payments: List["Payment"] = Relationship(back_populates="user")


# Patient-specific profile information
class PatientProfile(SQLModel, table=True):
    __tablename__ = "patient_profiles"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", unique=True)

    # Medical information
    medical_history: Optional[str] = Field(default=None, max_length=2000)
    allergies: Optional[str] = Field(default=None, max_length=1000)
    medications: Optional[str] = Field(default=None, max_length=1000)
    insurance_provider: Optional[str] = Field(default=None, max_length=100)
    insurance_number: Optional[str] = Field(default=None, max_length=100)

    # Additional patient data
    blood_type: Optional[str] = Field(default=None, max_length=5)
    chronic_conditions: Optional[str] = Field(default=None, max_length=1000)
    previous_dental_work: Optional[str] = Field(default=None, max_length=2000)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="patient_profile")
    treatment_records: List["TreatmentRecord"] = Relationship(back_populates="patient")


# Dentist-specific profile information
class DentistProfile(SQLModel, table=True):
    __tablename__ = "dentist_profiles"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", unique=True)

    # Professional information
    license_number: str = Field(max_length=100, unique=True)
    specialization: Optional[str] = Field(default=None, max_length=200)
    years_of_experience: Optional[int] = Field(default=None)
    education: Optional[str] = Field(default=None, max_length=1000)
    certifications: Optional[str] = Field(default=None, max_length=1000)

    # Work information
    bio: Optional[str] = Field(default=None, max_length=2000)
    consultation_fee: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    is_available_for_booking: bool = Field(default=True)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="dentist_profile")
    appointments: List["Appointment"] = Relationship(back_populates="dentist")
    schedule_blocks: List["DentistSchedule"] = Relationship(back_populates="dentist")
    treatment_records: List["TreatmentRecord"] = Relationship(back_populates="dentist")


# Clinic services offered
class Service(SQLModel, table=True):
    __tablename__ = "services"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    price: Decimal = Field(max_digits=10, decimal_places=2)
    duration_minutes: int = Field(default=60)  # Default appointment duration
    is_active: bool = Field(default=True)
    category: Optional[str] = Field(default=None, max_length=100)  # e.g., "Preventive", "Restorative"

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    appointments: List["Appointment"] = Relationship(back_populates="service")


# Dentist schedule management
class DentistSchedule(SQLModel, table=True):
    __tablename__ = "dentist_schedules"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    dentist_id: int = Field(foreign_key="dentist_profiles.id")

    # Schedule information
    day_of_week: int = Field()  # 0=Monday, 6=Sunday
    start_time: time = Field()
    end_time: time = Field()
    is_available: bool = Field(default=True)

    # For specific date blocks (overrides regular schedule)
    specific_date: Optional[date] = Field(default=None)
    reason: Optional[str] = Field(default=None, max_length=200)  # For unavailability

    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    dentist: DentistProfile = Relationship(back_populates="schedule_blocks")


# Appointment management
class Appointment(SQLModel, table=True):
    __tablename__ = "appointments"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(foreign_key="users.id")
    dentist_id: Optional[int] = Field(foreign_key="dentist_profiles.id", default=None)  # Can be "Any available"
    service_id: int = Field(foreign_key="services.id")

    # Appointment details
    appointment_date: date = Field()
    appointment_time: time = Field()
    duration_minutes: int = Field(default=60)
    status: AppointmentStatus = Field(default=AppointmentStatus.SCHEDULED)

    # Patient information
    symptoms: Optional[str] = Field(default=None, max_length=2000)
    notes: Optional[str] = Field(default=None, max_length=2000)
    patient_notes: Optional[str] = Field(default=None, max_length=2000)  # Patient's own notes

    # System fields
    confirmed_at: Optional[datetime] = Field(default=None)
    checked_in_at: Optional[datetime] = Field(default=None)
    started_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    cancelled_at: Optional[datetime] = Field(default=None)
    cancellation_reason: Optional[str] = Field(default=None, max_length=500)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    patient: User = Relationship(back_populates="patient_appointments")
    dentist: Optional[DentistProfile] = Relationship(back_populates="appointments")
    service: Service = Relationship(back_populates="appointments")
    treatment_records: List["TreatmentRecord"] = Relationship(back_populates="appointment")
    payments: List["Payment"] = Relationship(back_populates="appointment")


# Treatment records and medical history
class TreatmentRecord(SQLModel, table=True):
    __tablename__ = "treatment_records"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    appointment_id: int = Field(foreign_key="appointments.id")
    patient_id: int = Field(foreign_key="patient_profiles.id")
    dentist_id: int = Field(foreign_key="dentist_profiles.id")

    # Treatment information
    diagnosis: Optional[str] = Field(default=None, max_length=2000)
    treatment_provided: Optional[str] = Field(default=None, max_length=2000)
    dentist_notes: Optional[str] = Field(default=None, max_length=2000)

    # Prescriptions
    prescription: Optional[str] = Field(default=None, max_length=2000)
    prescription_pdf_path: Optional[str] = Field(default=None, max_length=500)

    # Treatment images
    images: List[str] = Field(default=[], sa_column=Column(JSON))  # URLs to treatment images

    # Follow-up information
    follow_up_required: bool = Field(default=False)
    follow_up_date: Optional[date] = Field(default=None)
    follow_up_notes: Optional[str] = Field(default=None, max_length=1000)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    appointment: Appointment = Relationship(back_populates="treatment_records")
    patient: PatientProfile = Relationship(back_populates="treatment_records")
    dentist: DentistProfile = Relationship(back_populates="treatment_records")


# Payment management
class Payment(SQLModel, table=True):
    __tablename__ = "payments"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    appointment_id: int = Field(foreign_key="appointments.id")

    # Payment details
    amount: Decimal = Field(max_digits=10, decimal_places=2)
    currency: str = Field(default="RWF", max_length=3)
    payment_method: PaymentMethod = Field()
    status: PaymentStatus = Field(default=PaymentStatus.PENDING)

    # Payment provider information
    mobile_money_provider: Optional[MobileMoneyProvider] = Field(default=None)
    mobile_money_number: Optional[str] = Field(default=None, max_length=20)
    transaction_id: Optional[str] = Field(default=None, max_length=100)  # External transaction ID
    reference_number: Optional[str] = Field(default=None, max_length=100)  # Internal reference

    # Card payment details (encrypted/tokenized)
    card_last_four: Optional[str] = Field(default=None, max_length=4)
    card_brand: Optional[str] = Field(default=None, max_length=20)  # Visa, MasterCard, etc.

    # Receipt and invoice
    invoice_pdf_path: Optional[str] = Field(default=None, max_length=500)
    receipt_pdf_path: Optional[str] = Field(default=None, max_length=500)

    # Payment timestamps
    paid_at: Optional[datetime] = Field(default=None)
    failed_at: Optional[datetime] = Field(default=None)
    refunded_at: Optional[datetime] = Field(default=None)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="payments")
    appointment: Appointment = Relationship(back_populates="payments")


# Notification system
class Notification(SQLModel, table=True):
    __tablename__ = "notifications"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: Optional[int] = Field(foreign_key="users.id", default=None)  # None for bulk notifications

    # Notification details
    type: NotificationType = Field()
    channel: NotificationChannel = Field()
    title: str = Field(max_length=200)
    message: str = Field(max_length=2000)

    # Delivery information
    recipient_email: Optional[str] = Field(default=None, max_length=255)
    recipient_phone: Optional[str] = Field(default=None, max_length=20)

    # Status tracking
    sent_at: Optional[datetime] = Field(default=None)
    delivered_at: Optional[datetime] = Field(default=None)
    read_at: Optional[datetime] = Field(default=None)
    failed_at: Optional[datetime] = Field(default=None)
    failure_reason: Optional[str] = Field(default=None, max_length=500)

    # Bulk notification reference
    bulk_notification_id: Optional[str] = Field(default=None, max_length=100)

    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: Optional[User] = Relationship(back_populates="notifications")


# OTP verification for phone/email
class OTPVerification(SQLModel, table=True):
    __tablename__ = "otp_verifications"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: Optional[int] = Field(foreign_key="users.id", default=None)

    # OTP details
    otp_code: str = Field(max_length=10)
    contact: str = Field(max_length=255)  # Email or phone number
    contact_type: str = Field(max_length=10)  # "email" or "phone"
    purpose: str = Field(max_length=50)  # "registration", "login", "password_reset"

    # Status
    is_verified: bool = Field(default=False)
    attempts: int = Field(default=0)
    verified_at: Optional[datetime] = Field(default=None)
    expires_at: datetime = Field()

    created_at: datetime = Field(default_factory=datetime.utcnow)


# System settings for admin
class SystemSetting(SQLModel, table=True):
    __tablename__ = "system_settings"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    key: str = Field(unique=True, max_length=100)
    value: str = Field(max_length=2000)
    description: Optional[str] = Field(default=None, max_length=500)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# Clinic hours configuration
class ClinicHours(SQLModel, table=True):
    __tablename__ = "clinic_hours"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    day_of_week: int = Field()  # 0=Monday, 6=Sunday
    open_time: Optional[time] = Field(default=None)
    close_time: Optional[time] = Field(default=None)
    is_open: bool = Field(default=True)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# Audit log for admin actions
class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_logs"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    action: str = Field(max_length=100)
    resource_type: str = Field(max_length=50)  # "user", "appointment", "payment", etc.
    resource_id: Optional[int] = Field(default=None)
    details: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    ip_address: Optional[str] = Field(default=None, max_length=45)
    user_agent: Optional[str] = Field(default=None, max_length=500)

    created_at: datetime = Field(default_factory=datetime.utcnow)


# Non-persistent schemas for validation and API


# User schemas
class UserCreate(SQLModel, table=False):
    email: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)
    password: Optional[str] = Field(default=None, max_length=100)
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    role: UserRole = Field(default=UserRole.PATIENT)
    preferred_language: str = Field(default="en", max_length=5)


class UserUpdate(SQLModel, table=False):
    first_name: Optional[str] = Field(default=None, max_length=100)
    last_name: Optional[str] = Field(default=None, max_length=100)
    date_of_birth: Optional[date] = Field(default=None)
    gender: Optional[str] = Field(default=None, max_length=10)
    address: Optional[str] = Field(default=None, max_length=500)
    city: Optional[str] = Field(default=None, max_length=100)
    district: Optional[str] = Field(default=None, max_length=100)
    emergency_contact_name: Optional[str] = Field(default=None, max_length=100)
    emergency_contact_phone: Optional[str] = Field(default=None, max_length=20)
    preferred_language: Optional[str] = Field(default=None, max_length=5)
    preferred_theme: Optional[str] = Field(default=None, max_length=10)


class PatientProfileUpdate(SQLModel, table=False):
    medical_history: Optional[str] = Field(default=None, max_length=2000)
    allergies: Optional[str] = Field(default=None, max_length=1000)
    medications: Optional[str] = Field(default=None, max_length=1000)
    blood_type: Optional[str] = Field(default=None, max_length=5)
    chronic_conditions: Optional[str] = Field(default=None, max_length=1000)
    insurance_provider: Optional[str] = Field(default=None, max_length=100)
    insurance_number: Optional[str] = Field(default=None, max_length=100)


class DentistProfileUpdate(SQLModel, table=False):
    specialization: Optional[str] = Field(default=None, max_length=200)
    bio: Optional[str] = Field(default=None, max_length=2000)
    consultation_fee: Optional[Decimal] = Field(default=None, max_digits=10, decimal_places=2)
    is_available_for_booking: Optional[bool] = Field(default=None)


# Appointment schemas
class AppointmentCreate(SQLModel, table=False):
    service_id: int
    dentist_id: Optional[int] = Field(default=None)  # None for "Any available"
    appointment_date: date
    appointment_time: time
    symptoms: Optional[str] = Field(default=None, max_length=2000)
    notes: Optional[str] = Field(default=None, max_length=2000)


class AppointmentUpdate(SQLModel, table=False):
    status: Optional[AppointmentStatus] = Field(default=None)
    dentist_id: Optional[int] = Field(default=None)
    appointment_date: Optional[date] = Field(default=None)
    appointment_time: Optional[time] = Field(default=None)
    symptoms: Optional[str] = Field(default=None, max_length=2000)
    notes: Optional[str] = Field(default=None, max_length=2000)


# Service schemas
class ServiceCreate(SQLModel, table=False):
    name: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    price: Decimal = Field(max_digits=10, decimal_places=2)
    duration_minutes: int = Field(default=60)
    category: Optional[str] = Field(default=None, max_length=100)


class ServiceUpdate(SQLModel, table=False):
    name: Optional[str] = Field(default=None, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    price: Optional[Decimal] = Field(default=None, max_digits=10, decimal_places=2)
    duration_minutes: Optional[int] = Field(default=None)
    category: Optional[str] = Field(default=None, max_length=100)
    is_active: Optional[bool] = Field(default=None)


# Treatment record schemas
class TreatmentRecordCreate(SQLModel, table=False):
    appointment_id: int
    diagnosis: Optional[str] = Field(default=None, max_length=2000)
    treatment_provided: Optional[str] = Field(default=None, max_length=2000)
    dentist_notes: Optional[str] = Field(default=None, max_length=2000)
    prescription: Optional[str] = Field(default=None, max_length=2000)
    follow_up_required: bool = Field(default=False)
    follow_up_date: Optional[date] = Field(default=None)
    follow_up_notes: Optional[str] = Field(default=None, max_length=1000)


class TreatmentRecordUpdate(SQLModel, table=False):
    diagnosis: Optional[str] = Field(default=None, max_length=2000)
    treatment_provided: Optional[str] = Field(default=None, max_length=2000)
    dentist_notes: Optional[str] = Field(default=None, max_length=2000)
    prescription: Optional[str] = Field(default=None, max_length=2000)
    follow_up_required: Optional[bool] = Field(default=None)
    follow_up_date: Optional[date] = Field(default=None)
    follow_up_notes: Optional[str] = Field(default=None, max_length=1000)


# Payment schemas
class PaymentCreate(SQLModel, table=False):
    appointment_id: int
    amount: Decimal = Field(max_digits=10, decimal_places=2)
    payment_method: PaymentMethod
    mobile_money_provider: Optional[MobileMoneyProvider] = Field(default=None)
    mobile_money_number: Optional[str] = Field(default=None, max_length=20)


class PaymentUpdate(SQLModel, table=False):
    status: Optional[PaymentStatus] = Field(default=None)
    transaction_id: Optional[str] = Field(default=None, max_length=100)
    reference_number: Optional[str] = Field(default=None, max_length=100)


# Schedule schemas
class DentistScheduleCreate(SQLModel, table=False):
    day_of_week: int
    start_time: time
    end_time: time
    specific_date: Optional[date] = Field(default=None)
    is_available: bool = Field(default=True)
    reason: Optional[str] = Field(default=None, max_length=200)


class DentistScheduleUpdate(SQLModel, table=False):
    start_time: Optional[time] = Field(default=None)
    end_time: Optional[time] = Field(default=None)
    is_available: Optional[bool] = Field(default=None)
    reason: Optional[str] = Field(default=None, max_length=200)


# Login and authentication schemas
class UserLogin(SQLModel, table=False):
    email_or_phone: str = Field(max_length=255)
    password: str = Field(max_length=100)


class OTPRequest(SQLModel, table=False):
    contact: str = Field(max_length=255)  # Email or phone
    contact_type: str = Field(max_length=10)  # "email" or "phone"
    purpose: str = Field(max_length=50)  # "registration", "login", "password_reset"


class OTPVerify(SQLModel, table=False):
    contact: str = Field(max_length=255)
    otp_code: str = Field(max_length=10)
    purpose: str = Field(max_length=50)
