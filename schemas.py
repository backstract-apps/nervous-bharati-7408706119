from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AttendanceRecords(BaseModel):
    employee_id: int
    check_in_dt: Optional[Any]=None
    check_out_dt: Optional[Any]=None
    attendance_date: str
    status: Optional[str]=None
    location_lat: Optional[float]=None
    location_lng: Optional[float]=None
    total_hours: Optional[float]=None
    synced_to_web: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadAttendanceRecords(BaseModel):
    employee_id: int
    check_in_dt: Optional[Any]=None
    check_out_dt: Optional[Any]=None
    attendance_date: str
    status: Optional[str]=None
    location_lat: Optional[float]=None
    location_lng: Optional[float]=None
    total_hours: Optional[float]=None
    synced_to_web: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EmployeeShiftAssignments(BaseModel):
    employee_id: int
    shift_schedule_id: int
    effective_date: str
    end_date: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadEmployeeShiftAssignments(BaseModel):
    employee_id: int
    shift_schedule_id: int
    effective_date: str
    end_date: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Employees(BaseModel):
    user_id: int
    full_name: str
    department: Optional[str]=None
    shift_type: Optional[str]=None
    role: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadEmployees(BaseModel):
    user_id: int
    full_name: str
    department: Optional[str]=None
    shift_type: Optional[str]=None
    role: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaveRequests(BaseModel):
    employee_id: int
    leave_type: Optional[str]=None
    start_date: str
    end_date: str
    status: Optional[str]=None
    notes: Optional[str]=None
    reviewed_by: Optional[Union[int, float]]=None
    reviewed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadLeaveRequests(BaseModel):
    employee_id: int
    leave_type: Optional[str]=None
    start_date: str
    end_date: str
    status: Optional[str]=None
    notes: Optional[str]=None
    reviewed_by: Optional[Union[int, float]]=None
    reviewed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationPreferences(BaseModel):
    employee_id: int
    check_in_reminder: Optional[Union[int, float]]=None
    late_alert: Optional[Union[int, float]]=None
    leave_approval_update: Optional[Union[int, float]]=None
    system_sync_alert: Optional[Union[int, float]]=None
    reminder_offset_minutes: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadNotificationPreferences(BaseModel):
    employee_id: int
    check_in_reminder: Optional[Union[int, float]]=None
    late_alert: Optional[Union[int, float]]=None
    leave_approval_update: Optional[Union[int, float]]=None
    system_sync_alert: Optional[Union[int, float]]=None
    reminder_offset_minutes: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    employee_id: int
    type: str
    message: str
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    employee_id: int
    type: str
    message: str
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShiftSchedules(BaseModel):
    shift_name: str
    start_time: str
    end_time: str
    grace_period_minutes: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadShiftSchedules(BaseModel):
    shift_name: str
    start_time: str
    end_time: str
    grace_period_minutes: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SyncLogs(BaseModel):
    entity_type: str
    entity_id: int
    sync_status: str
    sync_attempt_dt: Optional[Any]=None
    sync_response: Optional[str]=None
    retry_count: Optional[Union[int, float]]=None


class ReadSyncLogs(BaseModel):
    entity_type: str
    entity_id: int
    sync_status: str
    sync_attempt_dt: Optional[Any]=None
    sync_response: Optional[str]=None
    retry_count: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostEmployees(BaseModel):
    user_id: int = Field(...)
    full_name: str = Field(..., max_length=100)
    department: Optional[str]=None
    shift_type: Optional[str]=None
    role: Optional[str]=None
    is_active: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEmployeesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    full_name: str = Field(..., max_length=100)
    department: Optional[str]=None
    shift_type: Optional[str]=None
    role: Optional[str]=None
    is_active: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAttendanceRecords(BaseModel):
    employee_id: int = Field(...)
    check_in_dt: Optional[str]=None
    check_out_dt: Optional[str]=None
    attendance_date: str = Field(..., max_length=100)
    status: Optional[str]=None
    location_lat: Optional[Any]=None
    location_lng: Optional[Any]=None
    total_hours: Optional[Any]=None
    synced_to_web: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAttendanceRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: int = Field(...)
    check_in_dt: Optional[str]=None
    check_out_dt: Optional[str]=None
    attendance_date: str = Field(..., max_length=100)
    status: Optional[str]=None
    location_lat: Optional[Any]=None
    location_lng: Optional[Any]=None
    total_hours: Optional[Any]=None
    synced_to_web: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShiftSchedules(BaseModel):
    shift_name: str = Field(..., max_length=50)
    start_time: str = Field(..., max_length=8)
    end_time: str = Field(..., max_length=8)
    grace_period_minutes: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSyncLogs(BaseModel):
    entity_type: str = Field(..., max_length=50)
    entity_id: Union[int, float] = Field(...)
    sync_status: str = Field(..., max_length=20)
    sync_attempt_dt: Optional[str]=None
    sync_response: Optional[str]=None
    retry_count: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutSyncLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    entity_type: str = Field(..., max_length=50)
    entity_id: Union[int, float] = Field(...)
    sync_status: str = Field(..., max_length=20)
    sync_attempt_dt: Optional[str]=None
    sync_response: Optional[str]=None
    retry_count: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutShiftSchedulesId(BaseModel):
    id: str = Field(..., max_length=100)
    shift_name: str = Field(..., max_length=50)
    start_time: str = Field(..., max_length=8)
    end_time: str = Field(..., max_length=8)
    grace_period_minutes: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationPreferences(BaseModel):
    employee_id: Union[int, float] = Field(...)
    check_in_reminder: Optional[Union[int, float]]=None
    late_alert: Optional[Union[int, float]]=None
    leave_approval_update: Optional[Union[int, float]]=None
    system_sync_alert: Optional[Union[int, float]]=None
    reminder_offset_minutes: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEmployeeShiftAssignments(BaseModel):
    employee_id: Union[int, float] = Field(...)
    shift_schedule_id: Union[int, float] = Field(...)
    effective_date: str = Field(..., max_length=100)
    end_date: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEmployeeShiftAssignmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: Union[int, float] = Field(...)
    shift_schedule_id: Union[int, float] = Field(...)
    effective_date: str = Field(..., max_length=100)
    end_date: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaveRequests(BaseModel):
    employee_id: Union[int, float] = Field(...)
    leave_type: Optional[str]=None
    start_date: str = Field(..., max_length=100)
    end_date: str = Field(..., max_length=100)
    status: Optional[str]=None
    notes: Optional[str]=None
    reviewed_by: Optional[Union[int, float]]=None
    reviewed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaveRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: Union[int, float] = Field(...)
    leave_type: Optional[str]=None
    start_date: str = Field(..., max_length=100)
    end_date: str = Field(..., max_length=100)
    status: Optional[str]=None
    notes: Optional[str]=None
    reviewed_by: Optional[Union[int, float]]=None
    reviewed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: Union[int, float] = Field(...)
    check_in_reminder: Optional[Union[int, float]]=None
    late_alert: Optional[Union[int, float]]=None
    leave_approval_update: Optional[Union[int, float]]=None
    system_sync_alert: Optional[Union[int, float]]=None
    reminder_offset_minutes: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    employee_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=30)
    message: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=30)
    message: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetEmployeesIdQueryParams(BaseModel):
    """Query parameter validation for get_employees_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEmployeesIdQueryParams(BaseModel):
    """Query parameter validation for delete_employees_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAttendanceRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_attendance_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAttendanceRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_attendance_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShiftSchedulesIdQueryParams(BaseModel):
    """Query parameter validation for get_shift_schedules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSyncLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_sync_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSyncLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sync_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShiftSchedulesIdQueryParams(BaseModel):
    """Query parameter validation for delete_shift_schedules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEmployeeShiftAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_employee_shift_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEmployeeShiftAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_employee_shift_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
