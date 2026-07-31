"""
app/models/base.py
B2B Logistics SQLAlchemy table definitions.
Models: Carrier, Zone, Rate, Shipment
"""
import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean,
    ForeignKey, DateTime, Text
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Carrier(Base):
    """Freight carrier / logistics provider."""
    __tablename__ = "carriers"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    code = Column(String(20), unique=True, nullable=False)   # e.g. "FAST", "ECO"
    is_active = Column(Boolean, default=True, nullable=False)

    rates = relationship("Rate", back_populates="carrier")
    shipments = relationship("Shipment", back_populates="carrier")

    def __repr__(self):
        return f"<Carrier {self.code}>"


class Zone(Base):
    """Geographic delivery zone (origin → destination region pair)."""
    __tablename__ = "zones"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)               # e.g. "North → South"
    origin_region = Column(String(100), nullable=False)
    destination_region = Column(String(100), nullable=False)

    rates = relationship("Rate", back_populates="zone")

    def __repr__(self):
        return f"<Zone {self.name}>"


class Rate(Base):
    """Pricing matrix: per carrier × zone combination."""
    __tablename__ = "rates"

    id = Column(Integer, primary_key=True)
    carrier_id = Column(Integer, ForeignKey("carriers.id"), nullable=False)
    zone_id = Column(Integer, ForeignKey("zones.id"), nullable=False)
    base_rate = Column(Float, nullable=False)                # USD per kg
    fuel_surcharge_pct = Column(Float, default=0.0)         # percentage value, e.g. 8.0 = 8%
    max_weight = Column(Float, nullable=True)               # kg; NULL = no weight cap
    weight_unit = Column(String(10), default="kg")

    carrier = relationship("Carrier", back_populates="rates")
    zone = relationship("Zone", back_populates="rates")

    def __repr__(self):
        return f"<Rate carrier={self.carrier_id} zone={self.zone_id}>"


class Shipment(Base):
    """Individual freight shipment record."""
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True)
    tracking_number = Column(String(64), unique=True, nullable=False)
    carrier_id = Column(Integer, ForeignKey("carriers.id"), nullable=True)
    origin = Column(String(200), nullable=False)
    destination = Column(String(200), nullable=False)
    weight_kg = Column(Float, nullable=False)
    length_cm = Column(Float, nullable=True)
    width_cm = Column(Float, nullable=True)
    height_cm = Column(Float, nullable=True)
    status = Column(String(50), default="PENDING")           # PENDING, IN_TRANSIT, DELIVERED
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    carrier = relationship("Carrier", back_populates="shipments")

    def __repr__(self):
        return f"<Shipment {self.tracking_number}>"
