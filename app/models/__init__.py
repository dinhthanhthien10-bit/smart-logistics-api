"""app/models/__init__.py — export all models for easy import."""
from .base import Base, Carrier, Zone, Rate, Shipment

__all__ = ["Base", "Carrier", "Zone", "Rate", "Shipment"]
