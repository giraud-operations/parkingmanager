from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Vehicle:
    """Represente un vehicule connu par le parking."""

    plate: str
    vehicle_type: str
    owner: str
    color: str = ""
    is_parked: bool = False
    parked_since: datetime | None = None
    parked_duration: str = ""


@dataclass
class Parking:
    """Represente l'etat courant du parking."""

    capacity: int
    nb_vehicles: int = 0
    occupation_rate: float = 0.0


@dataclass
class ParkingEvent:
    """Represente une entree ou une sortie de vehicule."""

    event_id: str
    plate: str
    event_type: str
    event_datetime: datetime
    created_at: datetime = field(default_factory=datetime.now)
