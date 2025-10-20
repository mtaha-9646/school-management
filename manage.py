"""Management commands for the observation platform."""
from __future__ import annotations

import click
from flask.cli import with_appcontext

from app import create_app, db
from app.models import (
    AssessmentRecord,
    CoachingCycle,
    ContinuumDomain,
    ContinuumLevel,
    Department,
    Observation,
    School,
    User,
    UserRole,
)

app = create_app()


@app.cli.command("create-admin")
@click.argument("email")
@click.argument("password")
@with_appcontext
def create_admin(email: str, password: str) -> None:
    """Create an administrator account."""
    from werkzeug.security import generate_password_hash

    if User.query.filter_by(email=email).first():
        click.echo("User already exists")
        return

    admin_role = UserRole.query.filter_by(name="administrator").first()
    if not admin_role:
        admin_role = UserRole(name="administrator", description="Platform administrator")
        db.session.add(admin_role)
        db.session.commit()

    user = User(
        email=email,
        password_hash=generate_password_hash(password),
        first_name="Admin",
        last_name="User",
        role=admin_role,
    )
    db.session.add(user)
    db.session.commit()
    click.echo("Administrator account created")


@app.cli.command("seed-data")
@with_appcontext
def seed_data() -> None:
    """Populate the database with sample schools, roles, and continuum data."""
    if School.query.first():
        click.echo("Data already exists; skipping.")
        return

    school = School(name="FuturePath Academy", description="Innovative K-12 school")
    db.session.add(school)

    department = Department(name="Upper School", school=school)
    db.session.add(department)

    roles = {
        "teacher": UserRole(name="teacher", description="Classroom teacher"),
        "coach": UserRole(name="coach", description="Instructional coach"),
        "leader": UserRole(name="leader", description="School leader"),
    }
    db.session.add_all(roles.values())
    db.session.flush()

    from werkzeug.security import generate_password_hash

    teacher = User(
        email="teacher@example.com",
        first_name="Taylor",
        last_name="Rivera",
        password_hash=generate_password_hash("password123"),
        role=roles["teacher"],
        school=school,
        department=department,
    )
    coach = User(
        email="coach@example.com",
        first_name="Jordan",
        last_name="Lee",
        password_hash=generate_password_hash("password123"),
        role=roles["coach"],
        school=school,
        department=department,
    )
    db.session.add_all([teacher, coach])

    teaching_domain = ContinuumDomain(
        name="Teaching for Effective Learning",
        description="Instructional practices that foster engagement and mastery.",
    )
    assessment_domain = ContinuumDomain(
        name="Effective Assessment",
        description="Assessment practices aligned to student growth goals.",
    )
    db.session.add_all([teaching_domain, assessment_domain])
    db.session.flush()

    for level, label in enumerate(
        ["Not Yet", "Emerging", "Developing", "Effective", "Highly Effective", "Exemplary"],
        start=1,
    ):
        db.session.add(
            ContinuumLevel(
                domain=teaching_domain,
                level=level,
                label=label,
                descriptor=f"Teaching descriptor for {label.lower()} level.",
                timeline_weeks=level * 3,
            )
        )
        db.session.add(
            ContinuumLevel(
                domain=assessment_domain,
                level=level,
                label=label,
                descriptor=f"Assessment descriptor for {label.lower()} level.",
                timeline_weeks=level * 2,
            )
        )

    observation = Observation(
        observed=teacher,
        observer=coach,
        domain=teaching_domain,
        continuum_level=teaching_domain.levels[-2],
        strengths="Students were actively engaged in collaborative learning tasks.",
        next_steps="Co-plan formative checks to monitor misconceptions earlier in the lesson.",
    )
    db.session.add(observation)

    coaching_cycle = CoachingCycle(
        teacher=teacher,
        coaches=[coach],
        goal="Deepen formative assessment routines",
        status="in_progress",
    )
    db.session.add(coaching_cycle)

    assessment = AssessmentRecord(
        user=teacher,
        assessment_type="Formative Check",
        results="Exit ticket mastery at 78%",
        linked_observation=observation,
    )
    db.session.add(assessment)

    db.session.commit()
    click.echo("Seed data created.")


if __name__ == "__main__":
    app.run(debug=True)
