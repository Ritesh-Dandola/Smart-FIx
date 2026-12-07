from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(UTC)


class Employee(Base):
    __tablename__ = "employees"

    employee_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), unique=True, nullable=False, index=True)
    department: Mapped[str] = mapped_column(String(100), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    assets: Mapped[list["Asset"]] = relationship(
        back_populates="owner", cascade="all, delete-orphan"
    )
    requests: Mapped[list["ServiceRequest"]] = relationship(
        back_populates="employee", cascade="all, delete-orphan"
    )


class Engineer(Base):
    __tablename__ = "engineers"

    engineer_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), unique=True, nullable=False, index=True)
    specialization: Mapped[str] = mapped_column(String(100), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    assigned_requests: Mapped[list["ServiceRequest"]] = relationship(back_populates="engineer")


class Asset(Base):
    __tablename__ = "assets"

    asset_id: Mapped[str] = mapped_column(String(30), primary_key=True)
    asset_type: Mapped[str] = mapped_column(String(50), nullable=False)
    employee_id: Mapped[str] = mapped_column(
        String(20), ForeignKey("employees.employee_id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    owner: Mapped["Employee"] = relationship(back_populates="assets")
    requests: Mapped[list["ServiceRequest"]] = relationship(back_populates="asset")


class ServiceRequest(Base):
    __tablename__ = "service_requests"

    request_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    employee_id: Mapped[str] = mapped_column(
        String(20), ForeignKey("employees.employee_id", ondelete="CASCADE"), nullable=False
    )
    asset_id: Mapped[str] = mapped_column(
        String(30), ForeignKey("assets.asset_id", ondelete="RESTRICT"), nullable=False
    )
    engineer_id: Mapped[str | None] = mapped_column(
        String(20), ForeignKey("engineers.engineer_id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Open")
    resolution_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    employee: Mapped["Employee"] = relationship(back_populates="requests")
    engineer: Mapped["Engineer | None"] = relationship(back_populates="assigned_requests")
    asset: Mapped["Asset"] = relationship(back_populates="requests")
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="request", cascade="all, delete-orphan", order_by="Comment.created_at"
    )

    __table_args__ = (
        Index("idx_requests_employee_id", "employee_id"),
        Index("idx_requests_engineer_id", "engineer_id"),
        Index("idx_requests_status_priority", "status", "priority"),
        Index("idx_requests_created_at", "created_at"),
    )


class Comment(Base):
    __tablename__ = "comments"

    comment_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    request_id: Mapped[str] = mapped_column(
        String(20), ForeignKey("service_requests.request_id", ondelete="CASCADE"), nullable=False
    )
    author_id: Mapped[str] = mapped_column(String(20), nullable=False)
    author_name: Mapped[str] = mapped_column(String(100), nullable=False)
    author_role: Mapped[str] = mapped_column(String(20), nullable=False)
    comment: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    request: Mapped["ServiceRequest"] = relationship(back_populates="comments")

    __table_args__ = (Index("idx_comments_request_id", "request_id"),)
