"""
app/services/freight_calculator.py
Pure Python logistics calculation engine.

Rules:
  - No Flask imports. No API logic. No print().
  - All functions are independently testable.
  - Raises ValueError on invalid inputs (B2B standard contract).
"""
import logging
import math

logger = logging.getLogger(__name__)


# ── Validation helper ─────────────────────────────────────────────────────────

def _require_positive(value: float, name: str) -> None:
    """Raise ValueError if *value* is not strictly positive."""
    if value <= 0:
        raise ValueError(
            f"Invalid input: '{name}' must be a positive number, got {value}."
        )


# ── Core engine functions ──────────────────────────────────────────────────────

def calculate_dimensional_weight(
    length: float,
    width: float,
    height: float,
    divisor: float = 5000.0,
) -> float:
    """
    Calculate dimensional (volumetric) weight.

    Formula: (length × width × height) / divisor

    Args:
        length:  Package length in centimetres. Must be > 0.
        width:   Package width in centimetres. Must be > 0.
        height:  Package height in centimetres. Must be > 0.
        divisor: Volumetric divisor. Default 5000 (IATA standard, cm³/kg).
                 Must be > 0.

    Returns:
        Dimensional weight in kilograms (float).

    Raises:
        ValueError: If any dimension or divisor is <= 0.
    """
    _require_positive(length, "length")
    _require_positive(width, "width")
    _require_positive(height, "height")
    _require_positive(divisor, "divisor")

    volume_cm3 = length * width * height
    dim_weight = volume_cm3 / divisor

    logger.debug(
        "DIM weight | L=%.2f W=%.2f H=%.2f divisor=%.1f "
        "→ volume=%.2f cm³ → dim_weight=%.4f kg",
        length, width, height, divisor, volume_cm3, dim_weight,
    )

    return dim_weight


def estimate_shipping_cost(
    actual_weight: float,
    dim_weight: float,
    base_rate: float,
    fuel_surcharge_percentage: float = 0.0,
) -> float:
    """
    Estimate total freight cost using chargeable weight pricing.

    Logic:
        chargeable_weight = max(actual_weight, dim_weight)
        base_cost         = chargeable_weight × base_rate
        total_cost        = base_cost × (1 + fuel_surcharge_percentage / 100)

    Args:
        actual_weight:           Physical weight of the shipment in kg. Must be > 0.
        dim_weight:              Dimensional weight in kg. Must be > 0.
        base_rate:               Rate per kg in USD (or local currency). Must be > 0.
        fuel_surcharge_percentage: Fuel surcharge as a percentage (e.g., 8.0 = 8%).
                                 Must be >= 0. Defaults to 0.0 (no surcharge).

    Returns:
        Total shipping cost rounded to 2 decimal places (float).

    Raises:
        ValueError: If actual_weight, dim_weight, or base_rate is <= 0,
                    or if fuel_surcharge_percentage is negative.
    """
    _require_positive(actual_weight, "actual_weight")
    _require_positive(dim_weight, "dim_weight")
    _require_positive(base_rate, "base_rate")

    if fuel_surcharge_percentage < 0:
        raise ValueError(
            f"Invalid input: 'fuel_surcharge_percentage' must be >= 0, "
            f"got {fuel_surcharge_percentage}."
        )

    chargeable_weight = max(actual_weight, dim_weight)
    basis = "DIM weight" if dim_weight > actual_weight else "actual weight"

    logger.debug(
        "Chargeable weight | actual=%.3f kg  dim=%.3f kg → using %s (%.3f kg)",
        actual_weight, dim_weight, basis, chargeable_weight,
    )

    base_cost = chargeable_weight * base_rate

    surcharge_multiplier = 1 + (fuel_surcharge_percentage / 100)
    total_cost = base_cost * surcharge_multiplier

    logger.debug(
        "Cost estimate | chargeable=%.3f kg × rate=%.4f → base=%.4f  "
        "surcharge=%.1f%% → total=%.4f",
        chargeable_weight, base_rate, base_cost,
        fuel_surcharge_percentage, total_cost,
    )

    return round(total_cost, 2)
