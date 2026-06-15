from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """-FPQ7yAZZWW22G1UFEgqFHL-5t5OQxPsSw6SaIDMCa4="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """-FPQ7yAZZWW22G1UFEgqFHL-5t5OQxPsSw6SaIDMCa4="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_employees(
    request: Request,
    db: Session,
):

    query = db.query(models.Employees)

    employees_all = query.all()
    employees_all = (
        [new_data.to_dict() for new_data in employees_all]
        if employees_all
        else employees_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_all": employees_all},
    }
    return res


async def get_employees_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.id == id))

    employees_one = query.first()

    employees_one = (
        (
            employees_one.to_dict()
            if hasattr(employees_one, "to_dict")
            else vars(employees_one)
        )
        if employees_one
        else employees_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_one": employees_one},
    }
    return res


async def post_employees(
    request: Request,
    db: Session,
    raw_data: schemas.PostEmployees,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    department: str = raw_data.department
    shift_type: str = raw_data.shift_type
    role: str = raw_data.role
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "full_name": full_name,
        "is_active": is_active,
        "department": department,
        "shift_type": shift_type,
        "created_at_dt": created_at_dt,
    }
    new_employees = models.Employees(**record_to_be_added)
    db.add(new_employees)
    db.commit()
    db.refresh(new_employees)
    employees_inserted_record = new_employees.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_inserted_record": employees_inserted_record},
    }
    return res


async def put_employees_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEmployeesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    department: str = raw_data.department
    shift_type: str = raw_data.shift_type
    role: str = raw_data.role
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.id == id))
    employees_edited_record = query.first()

    if employees_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "full_name": full_name,
            "is_active": is_active,
            "department": department,
            "shift_type": shift_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(employees_edited_record, key, value)

        db.commit()

        db.refresh(employees_edited_record)

        employees_edited_record = (
            employees_edited_record.to_dict()
            if hasattr(employees_edited_record, "to_dict")
            else vars(employees_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_edited_record": employees_edited_record},
    }
    return res


async def delete_employees_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        employees_deleted = record_to_delete.to_dict()
    else:
        employees_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_deleted": employees_deleted},
    }
    return res


async def get_attendance_records(
    request: Request,
    db: Session,
):

    query = db.query(models.AttendanceRecords)

    attendance_records_all = query.all()
    attendance_records_all = (
        [new_data.to_dict() for new_data in attendance_records_all]
        if attendance_records_all
        else attendance_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_records_all": attendance_records_all},
    }
    return res


async def get_attendance_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AttendanceRecords)
    query = query.filter(and_(models.AttendanceRecords.id == id))

    attendance_records_one = query.first()

    attendance_records_one = (
        (
            attendance_records_one.to_dict()
            if hasattr(attendance_records_one, "to_dict")
            else vars(attendance_records_one)
        )
        if attendance_records_one
        else attendance_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_records_one": attendance_records_one},
    }
    return res


async def post_attendance_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostAttendanceRecords,
):
    employee_id: Union[int, float] = raw_data.employee_id
    check_in_dt: str = convert_to_datetime(raw_data.check_in_dt)
    check_out_dt: str = convert_to_datetime(raw_data.check_out_dt)
    attendance_date: str = convert_to_datetime(raw_data.attendance_date)
    status: str = raw_data.status
    location_lat: float = raw_data.location_lat
    location_lng: float = raw_data.location_lng
    total_hours: float = raw_data.total_hours
    synced_to_web: Union[int, float] = raw_data.synced_to_web
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "check_in_dt": check_in_dt,
        "employee_id": employee_id,
        "total_hours": total_hours,
        "check_out_dt": check_out_dt,
        "location_lat": location_lat,
        "location_lng": location_lng,
        "created_at_dt": created_at_dt,
        "synced_to_web": synced_to_web,
        "attendance_date": attendance_date,
    }
    new_attendance_records = models.AttendanceRecords(**record_to_be_added)
    db.add(new_attendance_records)
    db.commit()
    db.refresh(new_attendance_records)
    attendance_records_inserted_record = new_attendance_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "attendance_records_inserted_record": attendance_records_inserted_record
        },
    }
    return res


async def put_attendance_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAttendanceRecordsId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    check_in_dt: str = convert_to_datetime(raw_data.check_in_dt)
    check_out_dt: str = convert_to_datetime(raw_data.check_out_dt)
    attendance_date: str = convert_to_datetime(raw_data.attendance_date)
    status: str = raw_data.status
    location_lat: float = raw_data.location_lat
    location_lng: float = raw_data.location_lng
    total_hours: float = raw_data.total_hours
    synced_to_web: Union[int, float] = raw_data.synced_to_web
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AttendanceRecords)
    query = query.filter(and_(models.AttendanceRecords.id == id))
    attendance_records_edited_record = query.first()

    if attendance_records_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "check_in_dt": check_in_dt,
            "employee_id": employee_id,
            "total_hours": total_hours,
            "check_out_dt": check_out_dt,
            "location_lat": location_lat,
            "location_lng": location_lng,
            "created_at_dt": created_at_dt,
            "synced_to_web": synced_to_web,
            "attendance_date": attendance_date,
        }.items():
            setattr(attendance_records_edited_record, key, value)

        db.commit()

        db.refresh(attendance_records_edited_record)

        attendance_records_edited_record = (
            attendance_records_edited_record.to_dict()
            if hasattr(attendance_records_edited_record, "to_dict")
            else vars(attendance_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_records_edited_record": attendance_records_edited_record},
    }
    return res


async def get_sync_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.SyncLogs)

    sync_logs_all = query.all()
    sync_logs_all = (
        [new_data.to_dict() for new_data in sync_logs_all]
        if sync_logs_all
        else sync_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_logs_all": sync_logs_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def delete_attendance_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AttendanceRecords)
    query = query.filter(and_(models.AttendanceRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        attendance_records_deleted = record_to_delete.to_dict()
    else:
        attendance_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_records_deleted": attendance_records_deleted},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_shift_schedules(
    request: Request,
    db: Session,
):

    query = db.query(models.ShiftSchedules)

    shift_schedules_all = query.all()
    shift_schedules_all = (
        [new_data.to_dict() for new_data in shift_schedules_all]
        if shift_schedules_all
        else shift_schedules_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shift_schedules_all": shift_schedules_all},
    }
    return res


async def get_shift_schedules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShiftSchedules)
    query = query.filter(and_(models.ShiftSchedules.id == id))

    shift_schedules_one = query.first()

    shift_schedules_one = (
        (
            shift_schedules_one.to_dict()
            if hasattr(shift_schedules_one, "to_dict")
            else vars(shift_schedules_one)
        )
        if shift_schedules_one
        else shift_schedules_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shift_schedules_one": shift_schedules_one},
    }
    return res


async def post_shift_schedules(
    request: Request,
    db: Session,
    raw_data: schemas.PostShiftSchedules,
):
    shift_name: str = raw_data.shift_name
    start_time: str = convert_to_datetime(raw_data.start_time)
    end_time: str = convert_to_datetime(raw_data.end_time)
    grace_period_minutes: Union[int, float] = raw_data.grace_period_minutes
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "end_time": end_time,
        "is_active": is_active,
        "shift_name": shift_name,
        "start_time": start_time,
        "created_at_dt": created_at_dt,
        "grace_period_minutes": grace_period_minutes,
    }
    new_shift_schedules = models.ShiftSchedules(**record_to_be_added)
    db.add(new_shift_schedules)
    db.commit()
    db.refresh(new_shift_schedules)
    shift_schedules_inserted_record = new_shift_schedules.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shift_schedules_inserted_record": shift_schedules_inserted_record},
    }
    return res


async def get_notification_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationPreferences)

    notification_preferences_all = query.all()
    notification_preferences_all = (
        [new_data.to_dict() for new_data in notification_preferences_all]
        if notification_preferences_all
        else notification_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_all": notification_preferences_all},
    }
    return res


async def get_sync_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SyncLogs)
    query = query.filter(and_(models.SyncLogs.id == id))

    sync_logs_one = query.first()

    sync_logs_one = (
        (
            sync_logs_one.to_dict()
            if hasattr(sync_logs_one, "to_dict")
            else vars(sync_logs_one)
        )
        if sync_logs_one
        else sync_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_logs_one": sync_logs_one},
    }
    return res


async def post_sync_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostSyncLogs,
):
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    sync_status: str = raw_data.sync_status
    sync_attempt_dt: str = convert_to_datetime(raw_data.sync_attempt_dt)
    sync_response: str = raw_data.sync_response
    retry_count: Union[int, float] = raw_data.retry_count

    record_to_be_added = {
        "entity_id": entity_id,
        "entity_type": entity_type,
        "retry_count": retry_count,
        "sync_status": sync_status,
        "sync_response": sync_response,
        "sync_attempt_dt": sync_attempt_dt,
    }
    new_sync_logs = models.SyncLogs(**record_to_be_added)
    db.add(new_sync_logs)
    db.commit()
    db.refresh(new_sync_logs)
    sync_logs_inserted_record = new_sync_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_logs_inserted_record": sync_logs_inserted_record},
    }
    return res


async def put_sync_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSyncLogsId,
):
    id: str = raw_data.id
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    sync_status: str = raw_data.sync_status
    sync_attempt_dt: str = convert_to_datetime(raw_data.sync_attempt_dt)
    sync_response: str = raw_data.sync_response
    retry_count: Union[int, float] = raw_data.retry_count

    query = db.query(models.SyncLogs)
    query = query.filter(and_(models.SyncLogs.id == id))
    sync_logs_edited_record = query.first()

    if sync_logs_edited_record:
        for key, value in {
            "id": id,
            "entity_id": entity_id,
            "entity_type": entity_type,
            "retry_count": retry_count,
            "sync_status": sync_status,
            "sync_response": sync_response,
            "sync_attempt_dt": sync_attempt_dt,
        }.items():
            setattr(sync_logs_edited_record, key, value)

        db.commit()

        db.refresh(sync_logs_edited_record)

        sync_logs_edited_record = (
            sync_logs_edited_record.to_dict()
            if hasattr(sync_logs_edited_record, "to_dict")
            else vars(sync_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_logs_edited_record": sync_logs_edited_record},
    }
    return res


async def delete_sync_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SyncLogs)
    query = query.filter(and_(models.SyncLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sync_logs_deleted = record_to_delete.to_dict()
    else:
        sync_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_logs_deleted": sync_logs_deleted},
    }
    return res


async def put_shift_schedules_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShiftSchedulesId,
):
    id: str = raw_data.id
    shift_name: str = raw_data.shift_name
    start_time: str = convert_to_datetime(raw_data.start_time)
    end_time: str = convert_to_datetime(raw_data.end_time)
    grace_period_minutes: Union[int, float] = raw_data.grace_period_minutes
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ShiftSchedules)
    query = query.filter(and_(models.ShiftSchedules.id == id))
    shift_schedules_edited_record = query.first()

    if shift_schedules_edited_record:
        for key, value in {
            "id": id,
            "end_time": end_time,
            "is_active": is_active,
            "shift_name": shift_name,
            "start_time": start_time,
            "created_at_dt": created_at_dt,
            "grace_period_minutes": grace_period_minutes,
        }.items():
            setattr(shift_schedules_edited_record, key, value)

        db.commit()

        db.refresh(shift_schedules_edited_record)

        shift_schedules_edited_record = (
            shift_schedules_edited_record.to_dict()
            if hasattr(shift_schedules_edited_record, "to_dict")
            else vars(shift_schedules_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shift_schedules_edited_record": shift_schedules_edited_record},
    }
    return res


async def delete_shift_schedules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShiftSchedules)
    query = query.filter(and_(models.ShiftSchedules.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shift_schedules_deleted = record_to_delete.to_dict()
    else:
        shift_schedules_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shift_schedules_deleted": shift_schedules_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtb2hkbGF5ZWVxMTg0QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjkwZjZkOTE5MDEyOTRjYWNiYWMxNzI5YzdhMTk5OTZkIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogImxheWVlcW1vaGFtbWVkIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgyMTA0ODcyLCAiZXhwaXJ5X3RpbWUiOiAxNzgyMTA0ODcyfSuT1EK3c8Y7N8wZkK0GVAImz_QWvxO_n6KAYQ4wYi4sGRdPeLDWi-3yy-IZcpQke31We3MjChuIkKuEmE5Z_Ac",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_2eaaee2f69c74a35aee6d272d79b4cd4",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    notification_preferences_one = query.first()

    notification_preferences_one = (
        (
            notification_preferences_one.to_dict()
            if hasattr(notification_preferences_one, "to_dict")
            else vars(notification_preferences_one)
        )
        if notification_preferences_one
        else notification_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_one": notification_preferences_one},
    }
    return res


async def get_employee_shift_assignments(
    request: Request,
    db: Session,
):

    query = db.query(models.EmployeeShiftAssignments)

    employee_shift_assignments_all = query.all()
    employee_shift_assignments_all = (
        [new_data.to_dict() for new_data in employee_shift_assignments_all]
        if employee_shift_assignments_all
        else employee_shift_assignments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employee_shift_assignments_all": employee_shift_assignments_all},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def post_notification_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationPreferences,
):
    employee_id: Union[int, float] = raw_data.employee_id
    check_in_reminder: Union[int, float] = raw_data.check_in_reminder
    late_alert: Union[int, float] = raw_data.late_alert
    leave_approval_update: Union[int, float] = raw_data.leave_approval_update
    system_sync_alert: Union[int, float] = raw_data.system_sync_alert
    reminder_offset_minutes: Union[int, float] = raw_data.reminder_offset_minutes
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "late_alert": late_alert,
        "employee_id": employee_id,
        "updated_at_dt": updated_at_dt,
        "check_in_reminder": check_in_reminder,
        "system_sync_alert": system_sync_alert,
        "leave_approval_update": leave_approval_update,
        "reminder_offset_minutes": reminder_offset_minutes,
    }
    new_notification_preferences = models.NotificationPreferences(**record_to_be_added)
    db.add(new_notification_preferences)
    db.commit()
    db.refresh(new_notification_preferences)
    notification_preferences_inserted_record = new_notification_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_inserted_record": notification_preferences_inserted_record
        },
    }
    return res


async def get_leave_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaveRequests)

    leave_requests_all = query.all()
    leave_requests_all = (
        [new_data.to_dict() for new_data in leave_requests_all]
        if leave_requests_all
        else leave_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_all": leave_requests_all},
    }
    return res


async def get_employee_shift_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EmployeeShiftAssignments)
    query = query.filter(and_(models.EmployeeShiftAssignments.id == id))

    employee_shift_assignments_one = query.first()

    employee_shift_assignments_one = (
        (
            employee_shift_assignments_one.to_dict()
            if hasattr(employee_shift_assignments_one, "to_dict")
            else vars(employee_shift_assignments_one)
        )
        if employee_shift_assignments_one
        else employee_shift_assignments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employee_shift_assignments_one": employee_shift_assignments_one},
    }
    return res


async def post_employee_shift_assignments(
    request: Request,
    db: Session,
    raw_data: schemas.PostEmployeeShiftAssignments,
):
    employee_id: Union[int, float] = raw_data.employee_id
    shift_schedule_id: Union[int, float] = raw_data.shift_schedule_id
    effective_date: str = convert_to_datetime(raw_data.effective_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "end_date": end_date,
        "employee_id": employee_id,
        "created_at_dt": created_at_dt,
        "effective_date": effective_date,
        "shift_schedule_id": shift_schedule_id,
    }
    new_employee_shift_assignments = models.EmployeeShiftAssignments(
        **record_to_be_added
    )
    db.add(new_employee_shift_assignments)
    db.commit()
    db.refresh(new_employee_shift_assignments)
    employee_shift_assignments_inserted_record = (
        new_employee_shift_assignments.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "employee_shift_assignments_inserted_record": employee_shift_assignments_inserted_record
        },
    }
    return res


async def put_employee_shift_assignments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEmployeeShiftAssignmentsId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    shift_schedule_id: Union[int, float] = raw_data.shift_schedule_id
    effective_date: str = convert_to_datetime(raw_data.effective_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.EmployeeShiftAssignments)
    query = query.filter(and_(models.EmployeeShiftAssignments.id == id))
    employee_shift_assignments_edited_record = query.first()

    if employee_shift_assignments_edited_record:
        for key, value in {
            "id": id,
            "end_date": end_date,
            "employee_id": employee_id,
            "created_at_dt": created_at_dt,
            "effective_date": effective_date,
            "shift_schedule_id": shift_schedule_id,
        }.items():
            setattr(employee_shift_assignments_edited_record, key, value)

        db.commit()

        db.refresh(employee_shift_assignments_edited_record)

        employee_shift_assignments_edited_record = (
            employee_shift_assignments_edited_record.to_dict()
            if hasattr(employee_shift_assignments_edited_record, "to_dict")
            else vars(employee_shift_assignments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "employee_shift_assignments_edited_record": employee_shift_assignments_edited_record
        },
    }
    return res


async def delete_employee_shift_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EmployeeShiftAssignments)
    query = query.filter(and_(models.EmployeeShiftAssignments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        employee_shift_assignments_deleted = record_to_delete.to_dict()
    else:
        employee_shift_assignments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "employee_shift_assignments_deleted": employee_shift_assignments_deleted
        },
    }
    return res


async def get_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))

    leave_requests_one = query.first()

    leave_requests_one = (
        (
            leave_requests_one.to_dict()
            if hasattr(leave_requests_one, "to_dict")
            else vars(leave_requests_one)
        )
        if leave_requests_one
        else leave_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_one": leave_requests_one},
    }
    return res


async def post_leave_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaveRequests,
):
    employee_id: Union[int, float] = raw_data.employee_id
    leave_type: str = raw_data.leave_type
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    status: str = raw_data.status
    notes: str = raw_data.notes
    reviewed_by: Union[int, float] = raw_data.reviewed_by
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "status": status,
        "end_date": end_date,
        "leave_type": leave_type,
        "start_date": start_date,
        "employee_id": employee_id,
        "reviewed_by": reviewed_by,
        "created_at_dt": created_at_dt,
        "reviewed_at_dt": reviewed_at_dt,
    }
    new_leave_requests = models.LeaveRequests(**record_to_be_added)
    db.add(new_leave_requests)
    db.commit()
    db.refresh(new_leave_requests)
    leave_requests_inserted_record = new_leave_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_inserted_record": leave_requests_inserted_record},
    }
    return res


async def put_leave_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaveRequestsId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    leave_type: str = raw_data.leave_type
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    status: str = raw_data.status
    notes: str = raw_data.notes
    reviewed_by: Union[int, float] = raw_data.reviewed_by
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))
    leave_requests_edited_record = query.first()

    if leave_requests_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "status": status,
            "end_date": end_date,
            "leave_type": leave_type,
            "start_date": start_date,
            "employee_id": employee_id,
            "reviewed_by": reviewed_by,
            "created_at_dt": created_at_dt,
            "reviewed_at_dt": reviewed_at_dt,
        }.items():
            setattr(leave_requests_edited_record, key, value)

        db.commit()

        db.refresh(leave_requests_edited_record)

        leave_requests_edited_record = (
            leave_requests_edited_record.to_dict()
            if hasattr(leave_requests_edited_record, "to_dict")
            else vars(leave_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_edited_record": leave_requests_edited_record},
    }
    return res


async def delete_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leave_requests_deleted = record_to_delete.to_dict()
    else:
        leave_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_deleted": leave_requests_deleted},
    }
    return res


async def put_notification_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationPreferencesId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    check_in_reminder: Union[int, float] = raw_data.check_in_reminder
    late_alert: Union[int, float] = raw_data.late_alert
    leave_approval_update: Union[int, float] = raw_data.leave_approval_update
    system_sync_alert: Union[int, float] = raw_data.system_sync_alert
    reminder_offset_minutes: Union[int, float] = raw_data.reminder_offset_minutes
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))
    notification_preferences_edited_record = query.first()

    if notification_preferences_edited_record:
        for key, value in {
            "id": id,
            "late_alert": late_alert,
            "employee_id": employee_id,
            "updated_at_dt": updated_at_dt,
            "check_in_reminder": check_in_reminder,
            "system_sync_alert": system_sync_alert,
            "leave_approval_update": leave_approval_update,
            "reminder_offset_minutes": reminder_offset_minutes,
        }.items():
            setattr(notification_preferences_edited_record, key, value)

        db.commit()

        db.refresh(notification_preferences_edited_record)

        notification_preferences_edited_record = (
            notification_preferences_edited_record.to_dict()
            if hasattr(notification_preferences_edited_record, "to_dict")
            else vars(notification_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_edited_record": notification_preferences_edited_record
        },
    }
    return res


async def delete_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_preferences_deleted = record_to_delete.to_dict()
    else:
        notification_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_deleted": notification_preferences_deleted},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    employee_id: Union[int, float] = raw_data.employee_id
    type: str = raw_data.type
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "is_read": is_read,
        "message": message,
        "employee_id": employee_id,
        "created_at_dt": created_at_dt,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    type: str = raw_data.type
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "is_read": is_read,
            "message": message,
            "employee_id": employee_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """-FPQ7yAZZWW22G1UFEgqFHL-5t5OQxPsSw6SaIDMCa4=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
