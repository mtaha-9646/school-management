"""Routes powering the core user experience."""
from __future__ import annotations

from collections import defaultdict

from flask import Blueprint, render_template
from flask_login import current_user, login_required

from ..models import Observation, ContinuumDomain


main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Landing page that highlights the platform value proposition."""
    return render_template("landing.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    """Role-aware dashboard summarising the user's activity."""
    observations = Observation.query.filter_by(observed_id=current_user.id).all()
    domains = ContinuumDomain.query.all()

    domain_progress = defaultdict(lambda: {"current_level": None, "count": 0})
    for observation in observations:
        bucket = domain_progress[observation.domain.name]
        bucket["count"] += 1
        if observation.continuum_level:
            bucket["current_level"] = observation.continuum_level

    return render_template(
        "dashboard.html",
        domain_progress=domain_progress,
        domains=domains,
    )
