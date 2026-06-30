import json
from datetime import datetime
from pathlib import Path

from app.constants import DATA_DIR, EVENTS_DIR, VEHICLES_DIR
from app.models import ParkingEvent, Vehicle


ROOT_DIR = Path(__file__).resolve().parent.parent
BASE_DATA_DIR = (ROOT_DIR / DATA_DIR).resolve()
VEHICLES_PATH = BASE_DATA_DIR / VEHICLES_DIR
EVENTS_PATH = BASE_DATA_DIR / EVENTS_DIR


def ensure_data_dirs() -> None:
    """Cree les dossiers de donnees si besoin."""
    VEHICLES_PATH.mkdir(parents=True, exist_ok=True)
    EVENTS_PATH.mkdir(parents=True, exist_ok=True)


def vehicle_file_path(plate: str) -> Path:
    """Retourne le chemin JSON d'un vehicule."""
    return VEHICLES_PATH / f"vehicle_{plate}.json"


def event_file_path(event: ParkingEvent) -> Path:
    """Retourne le chemin JSON d'un evenement."""
    timestamp = event.event_datetime.strftime("%Y%m%dT%H%M%S")
    return EVENTS_PATH / f"event_{timestamp}_{event.plate}_{event.event_type}.json"


def vehicle_from_dict(data: dict) -> Vehicle:
    """Transforme un dictionnaire JSON en vehicule."""
    return Vehicle(
        plate=data["plate"],
        vehicle_type=data["vehicle_type"],
        color=data.get("color", ""),
        owner=data.get("owner", ""),
    )


def vehicle_to_dict(vehicle: Vehicle) -> dict:
    """Transforme un vehicule en dictionnaire JSON."""
    return {
        "plate": vehicle.plate,
        "vehicle_type": vehicle.vehicle_type,
        "color": vehicle.color,
        "owner": vehicle.owner,
    }


def event_from_dict(data: dict) -> ParkingEvent:
    """Transforme un dictionnaire JSON en evenement."""
    return ParkingEvent(
        event_id=data["event_id"],
        plate=data["plate"],
        event_type=data["event_type"],
        event_datetime=datetime.fromisoformat(data["event_datetime"]),
        created_at=datetime.fromisoformat(data["created_at"]),
    )


def event_to_dict(event: ParkingEvent) -> dict:
    """Transforme un evenement en dictionnaire JSON."""
    return {
        "event_id": event.event_id,
        "plate": event.plate,
        "event_type": event.event_type,
        "event_datetime": event.event_datetime.isoformat(timespec="seconds"),
        "created_at": event.created_at.isoformat(timespec="seconds"),
    }


def load_vehicles() -> list[Vehicle]:
    """Charge tous les vehicules depuis les fichiers JSON."""
    ensure_data_dirs()
    vehicles = []
    for path in sorted(VEHICLES_PATH.glob("vehicle_*.json")):
        with path.open(encoding="utf-8") as file:
            vehicles.append(vehicle_from_dict(json.load(file)))
    return vehicles


def load_vehicle(plate: str) -> Vehicle | None:
    """Charge un vehicule par sa plaque."""
    ensure_data_dirs()
    path = vehicle_file_path(plate)
    if not path.exists():
        return None
    with path.open(encoding="utf-8") as file:
        return vehicle_from_dict(json.load(file))


def save_vehicle(vehicle: Vehicle) -> None:
    """Enregistre un vehicule dans un fichier JSON."""
    ensure_data_dirs()
    with vehicle_file_path(vehicle.plate).open("w", encoding="utf-8") as file:
        json.dump(vehicle_to_dict(vehicle), file, ensure_ascii=False, indent=2)


def load_events() -> list[ParkingEvent]:
    """Charge tous les evenements depuis les fichiers JSON."""
    ensure_data_dirs()
    events = []
    for path in sorted(EVENTS_PATH.glob("event_*.json")):
        with path.open(encoding="utf-8") as file:
            events.append(event_from_dict(json.load(file)))
    return sorted(events, key=lambda event: event.event_datetime)


def load_events_for_vehicle(plate: str) -> list[ParkingEvent]:
    """Charge les evenements d'un vehicule."""
    return [event for event in load_events() if event.plate == plate]


def save_event(event: ParkingEvent) -> None:
    """Enregistre un evenement dans un fichier JSON."""
    ensure_data_dirs()
    with event_file_path(event).open("w", encoding="utf-8") as file:
        json.dump(event_to_dict(event), file, ensure_ascii=False, indent=2)
