"""
app/utils/seed_data.py
Idempotent B2B seed script — safe to run multiple times.

Strategy: truncate all seed tables in FK-safe order, then re-insert.
This guarantees a clean, reproducible dataset on every run.

Usage:
    python -m app.utils.seed_data
"""
import logging
import sys
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

# Allow running as __main__ from project root
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.models.base import Base, Carrier, Zone, Rate

logger = logging.getLogger(__name__)

# ── Seed payload ──────────────────────────────────────────────────────────────

_CARRIERS = [
    {"name": "FastDelivery B2B", "code": "FD-001",  "is_active": True},
    {"name": "Eco Logistics",    "code": "ECO-002", "is_active": True},
]

_ZONES = [
    {
        "name": "Zone A",
        "origin_region": "Urban",
        "destination_region": "Urban",
    },
    {
        "name": "Zone B",
        "origin_region": "Urban",
        "destination_region": "Suburban/Interstate",
    },
]

# Rates keyed by (carrier_code, zone_name) for readable lookup
_RATES = [
    {
        "carrier_code":          "FD-001",
        "zone_name":             "Zone A",
        "base_rate":             5.0,
        "fuel_surcharge_pct":    8.0,
        "max_weight":            100.0,
    },
    {
        "carrier_code":          "FD-001",
        "zone_name":             "Zone B",
        "base_rate":             12.0,
        "fuel_surcharge_pct":    10.0,
        "max_weight":            100.0,
    },
    {
        "carrier_code":          "ECO-002",
        "zone_name":             "Zone A",
        "base_rate":             4.5,
        "fuel_surcharge_pct":    5.0,
        "max_weight":            50.0,
    },
    {
        "carrier_code":          "ECO-002",
        "zone_name":             "Zone B",
        "base_rate":             10.0,
        "fuel_surcharge_pct":    6.0,
        "max_weight":            50.0,
    },
]


# ── Core seed function ────────────────────────────────────────────────────────

def run_seed(db_url: str = "sqlite:///logistics.db") -> None:
    """
    Truncate and re-populate all seed tables.
    Idempotent: calling this N times produces the same final DB state.
    """
    logger.info("Connecting to database: %s", db_url)
    engine = create_engine(db_url, echo=False)

    # Ensure schema exists (no-op if tables already present)
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        # ── Step 1: Truncate in FK-safe order (child tables first) ────────────
        logger.info("Clearing existing seed data...")
        session.execute(text("DELETE FROM rates"))
        session.execute(text("DELETE FROM shipments"))
        session.execute(text("DELETE FROM zones"))
        session.execute(text("DELETE FROM carriers"))
        session.commit()
        logger.info("All seed tables cleared.")

        # ── Step 2: Insert Carriers ───────────────────────────────────────────
        carriers_map: dict[str, Carrier] = {}
        for data in _CARRIERS:
            carrier = Carrier(**data)
            session.add(carrier)
            carriers_map[data["code"]] = carrier
            logger.info("  [+] Carrier: %s (%s)", data["name"], data["code"])

        session.flush()   # obtain auto-generated IDs before referencing in Rates

        # ── Step 3: Insert Zones ──────────────────────────────────────────────
        zones_map: dict[str, Zone] = {}
        for data in _ZONES:
            zone = Zone(**data)
            session.add(zone)
            zones_map[data["name"]] = zone
            logger.info(
                "  [+] Zone: %s  (%s -> %s)",
                data["name"], data["origin_region"], data["destination_region"],
            )

        session.flush()

        # ── Step 4: Insert Rates ──────────────────────────────────────────────
        for data in _RATES:
            carrier = carriers_map[data["carrier_code"]]
            zone    = zones_map[data["zone_name"]]
            rate = Rate(
                carrier_id=carrier.id,
                zone_id=zone.id,
                base_rate=data["base_rate"],
                fuel_surcharge_pct=data["fuel_surcharge_pct"],
                max_weight=data["max_weight"],
            )
            session.add(rate)
            logger.info(
                "  [+] Rate: %s + %s -> base=%.2f  surcharge=%.1f%%  max=%.1f kg",
                data["carrier_code"], data["zone_name"],
                data["base_rate"], data["fuel_surcharge_pct"], data["max_weight"],
            )

        session.commit()

    logger.info(
        "Seed complete: %d carriers | %d zones | %d rates",
        len(_CARRIERS), len(_ZONES), len(_RATES),
    )


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    run_seed()
