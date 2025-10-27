"""Database models for the observation and coaching platform."""
from __future__ import annotations

from datetime import datetime

from flask_login import UserMixin
from sqlalchemy import Enum, Table, Column, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .. import db, login_manager


coaching_cycle_coaches = Table(
    "coaching_cycle_coaches",
    db.metadata,
    Column("coaching_cycle_id", ForeignKey("coaching_cycles.id"), primary_key=True),
    Column("coach_id", ForeignKey("users.id"), primary_key=True),
)


class School(db.Model):
    __tablename__ = "schools"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True, nullable=False)
    description: Mapped[str | None]

    departments: Mapped[list[Department]] = relationship("Department", back_populates="school")
    users: Mapped[list[User]] = relationship("User", back_populates="school")

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"<School {self.name}>"


class Department(db.Model):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    school_id: Mapped[int] = mapped_column(ForeignKey("schools.id"), nullable=False)

    school: Mapped[School] = relationship("School", back_populates="departments")
    users: Mapped[list[User]] = relationship("User", back_populates="department")


class UserRole(db.Model):
    __tablename__ = "user_roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True, nullable=False)
    description: Mapped[str | None]

    users: Mapped[list[User]] = relationship("User", back_populates="role")


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(nullable=False)
    first_name: Mapped[str] = mapped_column(nullable=False)
    last_name: Mapped[str] = mapped_column(nullable=False)
    probation_status: Mapped[str | None]
    school_id: Mapped[int | None] = mapped_column(ForeignKey("schools.id"))
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id"))
    role_id: Mapped[int | None] = mapped_column(ForeignKey("user_roles.id"))

    school: Mapped[School | None] = relationship("School", back_populates="users")
    department: Mapped[Department | None] = relationship("Department", back_populates="users")
    role: Mapped[UserRole | None] = relationship("UserRole", back_populates="users")

    observations_made: Mapped[list[Observation]] = relationship(
        "Observation",
        foreign_keys="Observation.observer_id",
        back_populates="observer",
    )
    observations_received: Mapped[list[Observation]] = relationship(
        "Observation",
        foreign_keys="Observation.observed_id",
        back_populates="observed",
    )
    coaching_cycles: Mapped[list[CoachingCycle]] = relationship(
        "CoachingCycle", back_populates="teacher"
    )

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"<User {self.email}>"


@login_manager.user_loader
def load_user(user_id: str) -> User | None:
    return User.query.get(int(user_id))


class ContinuumDomain(db.Model):
    __tablename__ = "continuum_domains"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[str | None]

    levels: Mapped[list[ContinuumLevel]] = relationship(
        "ContinuumLevel", back_populates="domain", cascade="all, delete-orphan"
    )


class ContinuumLevel(db.Model):
    __tablename__ = "continuum_levels"

    id: Mapped[int] = mapped_column(primary_key=True)
    domain_id: Mapped[int] = mapped_column(ForeignKey("continuum_domains.id"), nullable=False)
    level: Mapped[int] = mapped_column(nullable=False)
    label: Mapped[str] = mapped_column(nullable=False)
    descriptor: Mapped[str | None]
    timeline_weeks: Mapped[int | None]

    domain: Mapped[ContinuumDomain] = relationship("ContinuumDomain", back_populates="levels")


class Observation(db.Model):
    __tablename__ = "observations"

    id: Mapped[int] = mapped_column(primary_key=True)
    observed_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    observer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    domain_id: Mapped[int] = mapped_column(ForeignKey("continuum_domains.id"), nullable=False)
    continuum_level_id: Mapped[int | None] = mapped_column(ForeignKey("continuum_levels.id"))
    strengths: Mapped[str | None]
    next_steps: Mapped[str | None]
    scheduled_for: Mapped[datetime] = mapped_column(nullable=False, default=datetime.utcnow)
    completed_at: Mapped[datetime | None]
    notes: Mapped[str | None]

    observed: Mapped[User] = relationship(
        "User", foreign_keys=[observed_id], back_populates="observations_received"
    )
    observer: Mapped[User] = relationship(
        "User", foreign_keys=[observer_id], back_populates="observations_made"
    )
    domain: Mapped[ContinuumDomain] = relationship("ContinuumDomain")
    continuum_level: Mapped[ContinuumLevel | None] = relationship("ContinuumLevel")
    artifacts: Mapped[list[Artifact]] = relationship(
        "Artifact", back_populates="observation", cascade="all, delete-orphan"
    )


class Artifact(db.Model):
    __tablename__ = "artifacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    observation_id: Mapped[int] = mapped_column(ForeignKey("observations.id"), nullable=False)
    file_name: Mapped[str] = mapped_column(nullable=False)
    url: Mapped[str | None]
    type: Mapped[str | None]

    observation: Mapped[Observation] = relationship("Observation", back_populates="artifacts")


class CoachingCycle(db.Model):
    __tablename__ = "coaching_cycles"

    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    goal: Mapped[str] = mapped_column(nullable=False)
    action_steps: Mapped[str | None]
    status: Mapped[str] = mapped_column(
        Enum("planned", "in_progress", "completed", name="coaching_status"),
        default="planned",
        nullable=False,
    )
    start_date: Mapped[datetime | None]
    target_date: Mapped[datetime | None]
    completed_at: Mapped[datetime | None]

    teacher: Mapped[User] = relationship("User", back_populates="coaching_cycles")
    coaches: Mapped[list[User]] = relationship(
        "User", secondary=coaching_cycle_coaches, backref="coaching_assignments"
    )


class Notification(db.Model):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    event: Mapped[str] = mapped_column(nullable=False)
    payload: Mapped[str | None]
    delivered: Mapped[bool] = mapped_column(default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False)

    user: Mapped[User] = relationship("User")


class AssessmentRecord(db.Model):
    __tablename__ = "assessment_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    assessment_type: Mapped[str] = mapped_column(nullable=False)
    results: Mapped[str | None]
    linked_observation_id: Mapped[int | None] = mapped_column(ForeignKey("observations.id"))
    recorded_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False)

    user: Mapped[User] = relationship("User")
    linked_observation: Mapped[Observation | None] = relationship("Observation")
