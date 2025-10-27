"""API endpoints for the Responsive Observation & Coaching Platform."""
from __future__ import annotations

from flask import Blueprint, jsonify
from flask_login import login_required

from ..models import ContinuumDomain, Observation


api_bp = Blueprint("api", __name__)


@api_bp.get("/status")
def status():
    """Simple heartbeat endpoint."""
    return jsonify({"status": "ok"})


@api_bp.get("/domains")
@login_required
def list_domains():
    domains = (
        ContinuumDomain.query.order_by(ContinuumDomain.name)
        .all()
    )
    return jsonify(
        [
            {
                "id": domain.id,
                "name": domain.name,
                "levels": [
                    {
                        "id": level.id,
                        "label": level.label,
                        "descriptor": level.descriptor,
                        "timelineWeeks": level.timeline_weeks,
                    }
                    for level in sorted(domain.levels, key=lambda lvl: lvl.level)
                ],
            }
            for domain in domains
        ]
    )


@api_bp.get("/observations")
@login_required
def list_observations():
    observations = Observation.query.limit(50).all()
    return jsonify(
        [
            {
                "id": obs.id,
                "observedId": obs.observed_id,
                "observerId": obs.observer_id,
                "domain": obs.domain.name,
                "continuumLevel": obs.continuum_level.label if obs.continuum_level else None,
                "scheduledFor": obs.scheduled_for.isoformat(),
                "completedAt": obs.completed_at.isoformat() if obs.completed_at else None,
            }
            for obs in observations
        ]
    )
