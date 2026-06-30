import re
from datetime import datetime

from app.constants import ALLOWED_VEHICLE_TYPES, PARKING_CAPACITY
from app.models import Parking, ParkingEvent, Vehicle
from app.storage import (
    load_events,
    load_events_for_vehicle,
    load_vehicle,
    load_vehicles,
    save_event,
    save_vehicle,
)


PLATE_PATTERN = re.compile(r"^[A-HJ-NP-TV-Z0-9]+$")


def normalize_plate(plate: str) -> str:
    """Nettoie une plaque saisie par l'utilisateur."""
    return plate.strip().upper()


def validate_plate(plate: str) -> None:
    """Verifie le format simple d'une plaque."""
    if not plate:
        raise ValueError("La plaque ne peut pas etre vide.")
    if not PLATE_PATTERN.match(plate):
        raise ValueError("La plaque doit contenir seulement des lettres autorisees et des chiffres.")


def validate_vehicle_type(vehicle_type: str) -> None:
    """Verifie que le type de vehicule est autorise."""
    if vehicle_type not in ALLOWED_VEHICLE_TYPES:
        raise ValueError("Le type de vehicule n'est pas autorise.")


def get_vehicle_status(plate: str) -> str:
    """Retourne parked ou outside pour un vehicule."""
    return "parked" if is_vehicle_parked(plate) else "outside"


def is_vehicle_parked(plate: str) -> bool:
    """Retourne True si le vehicule est actuellement gare."""
    events = load_events_for_vehicle(plate)
    if not events:
        return False
    latest_event = sorted(events, key=lambda event: event.event_datetime)[-1]
    return latest_event.event_type == "entry"


def get_parked_since(plate: str) -> datetime | None:
    """Retourne la date de la derniere entree non cloturee."""
    events = load_events_for_vehicle(plate)
    if not events:
        return None
    latest_event = sorted(events, key=lambda event: event.event_datetime)[-1]
    if latest_event.event_type != "entry":
        return None
    return latest_event.event_datetime


def get_parked_duration(plate: str) -> str:
    """Retourne une duree de stationnement lisible."""
    parked_since = get_parked_since(plate)
    if parked_since is None:
        return ""

    delta = datetime.now() - parked_since
    total_minutes = max(0, int(delta.total_seconds() // 60))
    days, remaining_minutes = divmod(total_minutes, 1440)
    hours, minutes = divmod(remaining_minutes, 60)

    parts = []
    if days:
        parts.append(f"{days} j")
    if hours:
        parts.append(f"{hours} h")
    parts.append(f"{minutes} min")
    return " ".join(parts)


def enrich_vehicle(vehicle: Vehicle) -> Vehicle:
    """Ajoute les champs calcules a un vehicule."""
    vehicle.is_parked = is_vehicle_parked(vehicle.plate)
    vehicle.parked_since = get_parked_since(vehicle.plate)
    vehicle.parked_duration = get_parked_duration(vehicle.plate)
    return vehicle


def create_vehicle(plate: str, vehicle_type: str, color: str = "", owner: str = "") -> Vehicle:
    """Cree un vehicule apres validation."""
    normalized_plate = normalize_plate(plate)
    validate_plate(normalized_plate)
    validate_vehicle_type(vehicle_type)

    if load_vehicle(normalized_plate) is not None:
        raise ValueError("Ce vehicule existe deja.")

    vehicle = Vehicle(
        plate=normalized_plate,
        vehicle_type=vehicle_type,
        color=color.strip(),
        owner=owner.strip(),
    )
    save_vehicle(vehicle)
    return vehicle


def update_vehicle(plate: str, vehicle_type: str, color: str = "", owner: str = "") -> Vehicle:
    """Modifie les champs d'un vehicule sauf sa plaque."""
    normalized_plate = normalize_plate(plate)
    vehicle = load_vehicle(normalized_plate)
    if vehicle is None:
        raise ValueError("Ce vehicule n'existe pas.")

    validate_vehicle_type(vehicle_type)
    vehicle.vehicle_type = vehicle_type
    vehicle.color = color.strip()
    vehicle.owner = owner.strip()
    save_vehicle(vehicle)
    return vehicle


def create_event(plate: str, event_type: str, event_datetime: datetime) -> ParkingEvent:
    """Cree un evenement parking valide."""
    normalized_plate = normalize_plate(plate)
    vehicle = load_vehicle(normalized_plate)
    if vehicle is None:
        raise ValueError("Ce vehicule n'existe pas.")
    if event_type not in ["entry", "exit"]:
        raise ValueError("Le type d'evenement est invalide.")

    previous_events = load_events_for_vehicle(normalized_plate)
    if previous_events:
        latest_event = sorted(previous_events, key=lambda event: event.event_datetime)[-1]
        if event_datetime < latest_event.event_datetime:
            raise ValueError("La date doit etre posterieure au dernier evenement du vehicule.")

    parked = is_vehicle_parked(normalized_plate)
    if event_type == "entry" and parked:
        raise ValueError("Ce vehicule est deja dans le parking.")
    if event_type == "exit" and not parked:
        raise ValueError("Ce vehicule n'est pas actuellement dans le parking.")

    timestamp = event_datetime.strftime("%Y%m%dT%H%M%S")
    event = ParkingEvent(
        event_id=f"event_{timestamp}_{normalized_plate}_{event_type}",
        plate=normalized_plate,
        event_type=event_type,
        event_datetime=event_datetime,
        created_at=datetime.now(),
    )
    save_event(event)
    return event


def get_parking_status() -> Parking:
    """Retourne l'etat courant du parking."""
    nb_vehicles = len(get_currently_parked_vehicles())
    occupation_rate = 0
    if PARKING_CAPACITY > 0:
        occupation_rate = round((nb_vehicles / PARKING_CAPACITY) * 100, 1)
    return Parking(
        capacity=PARKING_CAPACITY,
        nb_vehicles=nb_vehicles,
        occupation_rate=occupation_rate,
    )


def get_currently_parked_vehicles() -> list[Vehicle]:
    """Retourne les vehicules actuellement dans le parking."""
    return [enrich_vehicle(vehicle) for vehicle in load_vehicles() if is_vehicle_parked(vehicle.plate)]


def get_all_vehicles_with_status() -> list[Vehicle]:
    """Retourne tous les vehicules avec leurs champs calcules."""
    return [enrich_vehicle(vehicle) for vehicle in load_vehicles()]


def get_vehicle_events_newest_first(plate: str) -> list[ParkingEvent]:
    """Retourne l'historique d'un vehicule du plus recent au plus ancien."""
    normalized_plate = normalize_plate(plate)
    return sorted(
        load_events_for_vehicle(normalized_plate),
        key=lambda event: event.event_datetime,
        reverse=True,
    )


def get_latest_events(limit: int = 8) -> list[ParkingEvent]:
    """Retourne les derniers evenements du parking."""
    return sorted(load_events(), key=lambda event: event.event_datetime, reverse=True)[:limit]


# Suppression volontairement absente : conservation reglementaire de l'historique.
