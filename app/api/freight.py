"""
app/api/freight.py
B2B freight estimation endpoint.

Orchestration only — no logistics formulas here.
All calculations are delegated to app/services/freight_calculator.py.
"""
import logging

from flask import Blueprint, g, jsonify, request
from sqlalchemy.orm import joinedload

from app.models.base import Rate
from app.services.freight_calculator import (
    calculate_dimensional_weight,
    estimate_shipping_cost,
)
from app.utils.errors import InvalidDimensionsError, MissingParameterError, OutOfZoneError

logger = logging.getLogger(__name__)

freight_bp = Blueprint("freight", __name__, url_prefix="/api/v1/freight")


@freight_bp.post("/estimate")
def estimate():
    """
    POST /api/v1/freight/estimate

    Body (JSON):
        weight   (float) – actual shipment weight in kg
        length   (float) – package length in cm
        width    (float) – package width in cm
        height   (float) – package height in cm
        zone_id  (int)   – destination zone ID (see /zones in a future phase)

    Returns:
        200 – list of carrier quotes sorted cheapest first
        400 – missing or invalid parameters
    """
    body = request.get_json(silent=True) or {}

    # ── Input validation ──────────────────────────────────────────────────────────
    required_fields = ["weight", "length", "width", "height", "zone_id"]
    missing = [f for f in required_fields if body.get(f) is None]
    if missing:
        raise MissingParameterError(
            f"Missing required fields: {missing}"
        )

    try:
        weight  = float(body["weight"])
        length  = float(body["length"])
        width   = float(body["width"])
        height  = float(body["height"])
        zone_id = int(body["zone_id"])
    except (ValueError, TypeError) as exc:
        raise MissingParameterError(
            "All fields must be numeric values."
        ) from exc

    if any(v <= 0 for v in [weight, length, width, height]) or zone_id <= 0:
        raise InvalidDimensionsError(
            "All dimension and weight values must be strictly positive numbers."
        )

    # ── Database: fetch eligible rates for this zone ──────────────────────────
    # joinedload avoids N+1 queries — carrier data fetched in one SQL JOIN.
    rates = (
        g.db.query(Rate)
        .options(joinedload(Rate.carrier))
        .filter(Rate.zone_id == zone_id)
        .all()
    )

    if not rates:
        logger.info("No rates found for zone_id=%d", zone_id)
        raise OutOfZoneError(
            f"Zone {zone_id} does not exist or has no active carriers."
        )

    # ── Filter: remove carriers whose max_weight < shipment weight ────────────
    eligible_rates = [
        r for r in rates
        if r.max_weight is None or r.max_weight >= weight
    ]

    logger.info(
        "zone_id=%d | %d rates found, %d eligible for weight=%.2f kg",
        zone_id, len(rates), len(eligible_rates), weight,
    )

    if not eligible_rates:
        return jsonify({
            "success": True,
            "quotes": [],
            "zone_id": zone_id,
            "note": "No carriers available for this weight on the selected zone.",
        }), 200

    # ── Engine: calculate DIM weight once, then cost per carrier ─────────────
    try:
        dim_weight = calculate_dimensional_weight(length, width, height)
    except ValueError as exc:
        # Guard: should not reach here after input validation, but raises cleanly.
        raise InvalidDimensionsError(str(exc)) from exc

    quotes = []
    for rate in eligible_rates:
        cost = estimate_shipping_cost(
            actual_weight=weight,
            dim_weight=dim_weight,
            base_rate=rate.base_rate,
            fuel_surcharge_percentage=rate.fuel_surcharge_pct,
        )
        quotes.append({
            "carrier_name":         rate.carrier.name,
            "carrier_code":         rate.carrier.code,
            "cost":                 cost,
            "currency":             "USD",
            "chargeable_weight_kg": round(max(weight, dim_weight), 3),
            "dim_weight_kg":        round(dim_weight, 3),
            "actual_weight_kg":     weight,
        })

    # ── Sort: cheapest first ──────────────────────────────────────────────────
    quotes.sort(key=lambda q: q["cost"])

    return jsonify({"success": True, "quotes": quotes, "zone_id": zone_id}), 200
