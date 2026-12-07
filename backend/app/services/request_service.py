import math
from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import asc, desc, func
from sqlalchemy.orm import Session, joinedload

from app.models import Asset, Comment, Engineer, ServiceRequest
from app.schemas import (
    PaginatedRequestsOut,
    RequestStatsOut,
    RequestStatus,
    ServiceRequestCreate,
    ServiceRequestOut,
    ServiceRequestUpdate,
    UserProfile,
)

VALID_TRANSITIONS: dict[str, set[str]] = {
    RequestStatus.OPEN.value: {RequestStatus.ASSIGNED.value},
    RequestStatus.ASSIGNED.value: {RequestStatus.IN_PROGRESS.value},
    RequestStatus.IN_PROGRESS.value: {RequestStatus.RESOLVED.value},
    RequestStatus.RESOLVED.value: {RequestStatus.CLOSED.value},
    RequestStatus.CLOSED.value: set(),
}


def generate_request_id(db: Session) -> str:
    """Generate the next sequential SRxxx request identifier."""
    existing_ids = db.query(ServiceRequest.request_id).all()
    max_num = 100
    for (req_id,) in existing_ids:
        if req_id.startswith("SR") and req_id[2:].isdigit():
            max_num = max(max_num, int(req_id[2:]))
    return f"SR{max_num + 1}"


def to_request_out(sr: ServiceRequest) -> ServiceRequestOut:
    """Map a ServiceRequest ORM instance to its response schema."""
    return ServiceRequestOut(
        request_id=sr.request_id,
        employee_id=sr.employee_id,
        employee_name=sr.employee.name if sr.employee else None,
        department=sr.employee.department if sr.employee else None,
        asset_id=sr.asset_id,
        asset_type=sr.asset.asset_type if sr.asset else None,
        engineer_id=sr.engineer_id,
        engineer_name=sr.engineer.name if sr.engineer else None,
        title=sr.title,
        description=sr.description,
        priority=sr.priority,
        status=sr.status,
        resolution_notes=sr.resolution_notes,
        created_at=sr.created_at,
        resolved_at=sr.resolved_at,
        comments_count=len(sr.comments) if sr.comments is not None else 0,
    )


def get_authorized_request(db: Session, request_id: str, user: UserProfile) -> ServiceRequest:
    """Fetch a service request and enforce ownership for Employee users."""
    sr = (
        db.query(ServiceRequest)
        .options(
            joinedload(ServiceRequest.employee),
            joinedload(ServiceRequest.engineer),
            joinedload(ServiceRequest.asset),
            joinedload(ServiceRequest.comments),
        )
        .filter(ServiceRequest.request_id == request_id)
        .first()
    )
    if not sr:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Service request {request_id} does not exist.",
        )
    if user.role == "Employee" and sr.employee_id != user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to access this service request.",
        )
    return sr


def create_service_request(
    db: Session, payload: ServiceRequestCreate, user: UserProfile
) -> ServiceRequestOut:
    """Create an asset (if new) and persist a new service request."""
    asset = db.query(Asset).filter(Asset.asset_id == payload.asset_id).first()
    if not asset:
        asset = Asset(
            asset_id=payload.asset_id,
            asset_type=payload.asset_type.value,
            employee_id=user.user_id,
        )
        db.add(asset)
        db.flush()

    request_id = generate_request_id(db)
    sr = ServiceRequest(
        request_id=request_id,
        employee_id=user.user_id,
        asset_id=asset.asset_id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        priority=payload.priority.value,
        status=RequestStatus.OPEN.value,
    )
    db.add(sr)
    db.commit()
    db.refresh(sr)
    return to_request_out(get_authorized_request(db, sr.request_id, user))


def list_service_requests(
    db: Session,
    user: UserProfile,
    status_filter: str | None = None,
    priority_filter: str | None = None,
    search: str | None = None,
    page: int = 1,
    limit: int = 10,
    sort_by: str = "created_at",
    order: str = "desc",
) -> PaginatedRequestsOut:
    """Return paginated, sorted, and filtered service requests scoped by user role."""
    query = db.query(ServiceRequest).options(
        joinedload(ServiceRequest.employee),
        joinedload(ServiceRequest.engineer),
        joinedload(ServiceRequest.asset),
        joinedload(ServiceRequest.comments),
    )

    if user.role == "Employee":
        query = query.filter(ServiceRequest.employee_id == user.user_id)

    if status_filter:
        query = query.filter(ServiceRequest.status == status_filter)
    if priority_filter:
        query = query.filter(ServiceRequest.priority == priority_filter)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            ServiceRequest.title.ilike(pattern)
            | ServiceRequest.request_id.ilike(pattern)
            | ServiceRequest.asset_id.ilike(pattern)
        )

    total = query.count()
    sort_columns = {
        "created_at": ServiceRequest.created_at,
        "priority": ServiceRequest.priority,
        "status": ServiceRequest.status,
        "request_id": ServiceRequest.request_id,
    }
    sort_col = sort_columns.get(sort_by, ServiceRequest.created_at)
    order_fn = asc if order.lower() == "asc" else desc

    offset = (page - 1) * limit
    items = query.order_by(order_fn(sort_col)).offset(offset).limit(limit).all()
    total_pages = max(1, math.ceil(total / limit)) if total > 0 else 1

    return PaginatedRequestsOut(
        total=total,
        page=page,
        limit=limit,
        total_pages=total_pages,
        items=[to_request_out(item) for item in items],
    )


def get_request_stats(db: Session, user: UserProfile) -> RequestStatsOut:
    """Compute request counts grouped by status, scoped to the current user's role."""
    query = db.query(ServiceRequest.status, func.count(ServiceRequest.request_id))
    if user.role == "Employee":
        query = query.filter(ServiceRequest.employee_id == user.user_id)
    rows = query.group_by(ServiceRequest.status).all()
    counts = {row[0]: row[1] for row in rows}
    total = sum(counts.values())
    return RequestStatsOut(
        total=total,
        open=counts.get(RequestStatus.OPEN.value, 0),
        assigned=counts.get(RequestStatus.ASSIGNED.value, 0),
        in_progress=counts.get(RequestStatus.IN_PROGRESS.value, 0),
        resolved=counts.get(RequestStatus.RESOLVED.value, 0),
        closed=counts.get(RequestStatus.CLOSED.value, 0),
    )


def update_service_request(
    db: Session, request_id: str, payload: ServiceRequestUpdate, user: UserProfile
) -> ServiceRequestOut:
    """Update request details (Employees may only edit their own Open requests)."""
    sr = get_authorized_request(db, request_id, user)
    if user.role == "Employee" and sr.status != RequestStatus.OPEN.value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Employees can only edit service requests while they are Open.",
        )

    if payload.asset_id is not None:
        asset = db.query(Asset).filter(Asset.asset_id == payload.asset_id).first()
        if not asset:
            asset = Asset(
                asset_id=payload.asset_id,
                asset_type=(payload.asset_type.value if payload.asset_type else "Laptop"),
                employee_id=sr.employee_id,
            )
            db.add(asset)
            db.flush()
        sr.asset_id = asset.asset_id

    if payload.title is not None:
        sr.title = payload.title.strip()
    if payload.description is not None:
        sr.description = payload.description.strip()
    if payload.priority is not None:
        sr.priority = payload.priority.value
    if payload.resolution_notes is not None and user.role == "Engineer":
        sr.resolution_notes = payload.resolution_notes.strip()

    db.commit()
    return to_request_out(get_authorized_request(db, request_id, user))


def assign_engineer(
    db: Session, request_id: str, engineer_id: str, user: UserProfile
) -> ServiceRequestOut:
    """Assign a support engineer and transition an Open request to Assigned."""
    sr = get_authorized_request(db, request_id, user)
    engineer = db.query(Engineer).filter(Engineer.engineer_id == engineer_id).first()
    if not engineer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Support engineer {engineer_id} not found.",
        )

    sr.engineer_id = engineer.engineer_id
    if sr.status == RequestStatus.OPEN.value:
        sr.status = RequestStatus.ASSIGNED.value

    db.commit()
    return to_request_out(get_authorized_request(db, request_id, user))


def update_request_status(
    db: Session,
    request_id: str,
    new_status: RequestStatus,
    resolution_notes: str | None,
    user: UserProfile,
) -> ServiceRequestOut:
    """Transition a service request status while enforcing the lifecycle state machine."""
    sr = get_authorized_request(db, request_id, user)
    allowed = VALID_TRANSITIONS.get(sr.status, set())
    if new_status.value not in allowed:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Invalid status transition from {sr.status} to {new_status.value}.",
        )

    sr.status = new_status.value
    if resolution_notes is not None:
        sr.resolution_notes = resolution_notes.strip()
    if new_status in (RequestStatus.RESOLVED, RequestStatus.CLOSED) and sr.resolved_at is None:
        sr.resolved_at = datetime.now(UTC)

    db.commit()
    return to_request_out(get_authorized_request(db, request_id, user))


def delete_service_request(db: Session, request_id: str, user: UserProfile) -> None:
    """Delete an Open service request (Support Engineer only)."""
    sr = get_authorized_request(db, request_id, user)
    if sr.status != RequestStatus.OPEN.value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only Open service requests can be deleted.",
        )
    db.delete(sr)
    db.commit()


def add_comment(db: Session, request_id: str, text: str, user: UserProfile) -> Comment:
    """Add a comment to an authorized service request."""
    get_authorized_request(db, request_id, user)
    comment = Comment(
        request_id=request_id,
        author_id=user.user_id,
        author_name=user.name,
        author_role=user.role,
        comment=text.strip(),
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment
