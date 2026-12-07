from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.schemas import (
    AssignEngineerRequest,
    CommentCreate,
    CommentOut,
    PaginatedRequestsOut,
    RequestStatsOut,
    ServiceRequestCreate,
    ServiceRequestOut,
    ServiceRequestUpdate,
    StatusUpdateRequest,
    UserProfile,
)
from app.services import request_service

router = APIRouter(prefix="/requests", tags=["Service Requests"])


@router.post("", response_model=ServiceRequestOut, status_code=status.HTTP_201_CREATED)
def create_request(
    payload: ServiceRequestCreate,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> ServiceRequestOut:
    """Create a new IT service request for the logged-in user."""
    if current_user.role != "Employee":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employees can raise service requests.",
        )
    return request_service.create_service_request(db, payload, current_user)


@router.get("/stats", response_model=RequestStatsOut)
def get_stats(
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> RequestStatsOut:
    """Return request counts grouped by lifecycle status."""
    return request_service.get_request_stats(db, current_user)


@router.get("", response_model=PaginatedRequestsOut)
def list_requests(
    status_filter: str | None = Query(default=None, alias="status"),
    priority_filter: str | None = Query(default=None, alias="priority"),
    search: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    sort_by: str = Query(default="created_at"),
    order: str = Query(default="desc"),
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> PaginatedRequestsOut:
    """Retrieve paginated, sorted, and filtered service requests."""
    return request_service.list_service_requests(
        db=db,
        user=current_user,
        status_filter=status_filter,
        priority_filter=priority_filter,
        search=search,
        page=page,
        limit=limit,
        sort_by=sort_by,
        order=order,
    )


@router.get("/{request_id}", response_model=ServiceRequestOut)
def get_request(
    request_id: str,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> ServiceRequestOut:
    """Retrieve a specific service request by ID."""
    sr = request_service.get_authorized_request(db, request_id, current_user)
    return request_service.to_request_out(sr)


@router.put("/{request_id}", response_model=ServiceRequestOut)
def update_request(
    request_id: str,
    payload: ServiceRequestUpdate,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> ServiceRequestOut:
    """Update details of a service request."""
    return request_service.update_service_request(db, request_id, payload, current_user)


@router.patch("/{request_id}/assign", response_model=ServiceRequestOut)
def assign_request(
    request_id: str,
    payload: AssignEngineerRequest,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> ServiceRequestOut:
    """Assign a support engineer to a service request (Support Engineer only)."""
    if current_user.role != "Engineer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to assign service requests.",
        )
    return request_service.assign_engineer(db, request_id, payload.engineer_id, current_user)


@router.patch("/{request_id}/status", response_model=ServiceRequestOut)
def update_status(
    request_id: str,
    payload: StatusUpdateRequest,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> ServiceRequestOut:
    """Update the lifecycle status of a service request (Support Engineer only)."""
    if current_user.role != "Engineer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update request status.",
        )
    return request_service.update_request_status(
        db, request_id, payload.status, payload.resolution_notes, current_user
    )


@router.delete("/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_request(
    request_id: str,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> Response:
    """Delete an Open service request (Support Engineer only)."""
    if current_user.role != "Engineer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete service requests.",
        )
    request_service.delete_service_request(db, request_id, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{request_id}/comments",
    response_model=CommentOut,
    status_code=status.HTTP_201_CREATED,
)
def add_comment(
    request_id: str,
    payload: CommentCreate,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> CommentOut:
    """Add a comment to an authorized service request."""
    comment = request_service.add_comment(db, request_id, payload.comment, current_user)
    return CommentOut.model_validate(comment)


@router.get("/{request_id}/comments", response_model=list[CommentOut])
def get_comments(
    request_id: str,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> list[CommentOut]:
    """Retrieve all comments for an authorized service request."""
    sr = request_service.get_authorized_request(db, request_id, current_user)
    return [CommentOut.model_validate(c) for c in sr.comments]
