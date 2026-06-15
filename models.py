from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AttendanceRecords(Base):
    __tablename__ = "attendance_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer)
    check_in_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    check_out_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    attendance_date = Column(String)
    status = Column(String, nullable=True)
    location_lat = Column(Float, nullable=True)
    location_lng = Column(Float, nullable=True)
    total_hours = Column(Float, nullable=True)
    synced_to_web = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class EmployeeShiftAssignments(Base):
    __tablename__ = "employee_shift_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer)
    shift_schedule_id = Column(Integer)
    effective_date = Column(String)
    end_date = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Employees(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    full_name = Column(String)
    department = Column(String, nullable=True)
    shift_type = Column(String, nullable=True)
    role = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LeaveRequests(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer)
    leave_type = Column(String, nullable=True)
    start_date = Column(String)
    end_date = Column(String)
    status = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    reviewed_by = Column(Integer, nullable=True)
    reviewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationPreferences(Base):
    __tablename__ = "notification_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer)
    check_in_reminder = Column(Integer, nullable=True)
    late_alert = Column(Integer, nullable=True)
    leave_approval_update = Column(Integer, nullable=True)
    system_sync_alert = Column(Integer, nullable=True)
    reminder_offset_minutes = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer)
    type = Column(String)
    message = Column(String)
    is_read = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ShiftSchedules(Base):
    __tablename__ = "shift_schedules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    shift_name = Column(String)
    start_time = Column(String)
    end_time = Column(String)
    grace_period_minutes = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SyncLogs(Base):
    __tablename__ = "sync_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_type = Column(String)
    entity_id = Column(Integer)
    sync_status = Column(String)
    sync_attempt_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    sync_response = Column(String, nullable=True)
    retry_count = Column(Integer, nullable=True)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


