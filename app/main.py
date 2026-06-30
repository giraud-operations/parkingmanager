from datetime import datetime
from urllib.parse import urlencode

from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.constants import ALLOWED_VEHICLE_TYPES, PARKING_NAME
from app.services import (
    create_event,
    create_vehicle,
    enrich_vehicle,
    get_all_vehicles_with_status,
    get_currently_parked_vehicles,
    get_latest_events,
    get_parking_status,
    get_vehicle_events_newest_first,
    normalize_plate,
    update_vehicle,
)
from app.storage import ensure_data_dirs, load_vehicle


app = FastAPI(title=PARKING_NAME)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.on_event("startup")
def startup() -> None:
    """Prépare les dossiers JSON au démarrage."""
    ensure_data_dirs()


def now_for_input() -> str:
    """Retourne la date actuelle pour un champ datetime-local."""
    return datetime.now().strftime("%Y-%m-%dT%H:%M")


def redirect_to(path: str, **params: str) -> RedirectResponse:
    """Redirige vers une page avec des paramètres simples."""
    if params:
        path = f"{path}?{urlencode(params)}"
    return RedirectResponse(path, status_code=303)


def parse_event_datetime(value: str) -> datetime:
    """Convertit la date venant du formulaire."""
    if not value:
        return datetime.now()
    return datetime.fromisoformat(value)


def index_context(request: Request, error: str = "", success: str = "") -> dict:
    """Construit le contexte commun de la page d'accueil."""
    return {
        "request": request,
        "parking_name": PARKING_NAME,
        "parking": get_parking_status(),
        "parked_vehicles": get_currently_parked_vehicles(),
        "vehicles": get_all_vehicles_with_status(),
        "latest_events": get_latest_events(),
        "now_value": now_for_input(),
        "error": error or request.query_params.get("error", ""),
        "success": success or request.query_params.get("success", ""),
    }


@app.get("/")
def home(request: Request):
    """Affiche l'accueil du parking."""
    return templates.TemplateResponse(request, "index.html", index_context(request))


@app.get("/parking")
def parking(request: Request):
    """Affiche l'état global du parking."""
    return templates.TemplateResponse(request, "parking.html", index_context(request))


@app.get("/vehicles")
def vehicles(request: Request):
    """Affiche la liste des véhicules."""
    return templates.TemplateResponse(request, "parking.html", index_context(request))


@app.get("/vehicles/new")
def new_vehicle(request: Request):
    """Affiche le formulaire de création."""
    return templates.TemplateResponse(
        request,
        "vehicle_form.html",
        {
            "request": request,
            "parking_name": PARKING_NAME,
            "vehicle": None,
            "vehicle_types": ALLOWED_VEHICLE_TYPES,
            "error": "",
            "is_edit": False,
        },
    )


@app.post("/vehicles/new")
def create_vehicle_route(
    request: Request,
    plate: str = Form(...),
    vehicle_type: str = Form(...),
    owner: str = Form(""),
):
    """Crée un véhicule depuis le formulaire."""
    try:
        vehicle = create_vehicle(plate=plate, vehicle_type=vehicle_type, owner=owner)
    except ValueError as error:
        return templates.TemplateResponse(
            request,
            "vehicle_form.html",
            {
                "request": request,
                "parking_name": PARKING_NAME,
                "vehicle": {
                    "plate": normalize_plate(plate),
                    "vehicle_type": vehicle_type,
                    "owner": owner,
                },
                "vehicle_types": ALLOWED_VEHICLE_TYPES,
                "error": str(error),
                "is_edit": False,
            },
            status_code=400,
        )
    return redirect_to(f"/vehicles/{vehicle.plate}", success="Véhicule créé.")


@app.get("/vehicles/{plate}")
def vehicle_detail(request: Request, plate: str):
    """Affiche la fiche d'un véhicule."""
    normalized_plate = normalize_plate(plate)
    vehicle = load_vehicle(normalized_plate)
    if vehicle is None:
        return templates.TemplateResponse(
            request,
            "vehicle_detail.html",
            {
                "request": request,
                "parking_name": PARKING_NAME,
                "vehicle": None,
                "events": [],
                "now_value": now_for_input(),
                "error": "Ce véhicule n'existe pas.",
                "success": "",
            },
            status_code=404,
        )

    return templates.TemplateResponse(
        request,
        "vehicle_detail.html",
        {
            "request": request,
            "parking_name": PARKING_NAME,
            "vehicle": enrich_vehicle(vehicle),
            "events": get_vehicle_events_newest_first(normalized_plate),
            "now_value": now_for_input(),
            "error": request.query_params.get("error", ""),
            "success": request.query_params.get("success", ""),
        },
    )


@app.get("/vehicles/{plate}/edit")
def edit_vehicle(request: Request, plate: str):
    """Affiche le formulaire de modification."""
    normalized_plate = normalize_plate(plate)
    vehicle = load_vehicle(normalized_plate)
    if vehicle is None:
        return redirect_to("/", error="Ce véhicule n'existe pas.")

    return templates.TemplateResponse(
        request,
        "vehicle_form.html",
        {
            "request": request,
            "parking_name": PARKING_NAME,
            "vehicle": vehicle,
            "vehicle_types": ALLOWED_VEHICLE_TYPES,
            "error": "",
            "is_edit": True,
        },
    )


@app.post("/vehicles/{plate}/edit")
def update_vehicle_route(
    request: Request,
    plate: str,
    vehicle_type: str = Form(...),
    owner: str = Form(""),
):
    """Modifie un véhicule depuis le formulaire."""
    normalized_plate = normalize_plate(plate)
    try:
        vehicle = update_vehicle(normalized_plate, vehicle_type=vehicle_type, owner=owner)
    except ValueError as error:
        return templates.TemplateResponse(
            request,
            "vehicle_form.html",
            {
                "request": request,
                "parking_name": PARKING_NAME,
                "vehicle": {
                    "plate": normalized_plate,
                    "vehicle_type": vehicle_type,
                    "owner": owner,
                },
                "vehicle_types": ALLOWED_VEHICLE_TYPES,
                "error": str(error),
                "is_edit": True,
            },
            status_code=400,
        )
    return redirect_to(f"/vehicles/{vehicle.plate}", success="Véhicule modifié.")


@app.post("/vehicles/{plate}/events")
def create_vehicle_event(
    plate: str,
    event_type: str = Form(...),
    event_datetime: str = Form(""),
):
    """Crée un événement pour un véhicule."""
    normalized_plate = normalize_plate(plate)
    try:
        create_event(
            plate=normalized_plate,
            event_type=event_type,
            event_datetime=parse_event_datetime(event_datetime),
        )
    except ValueError as error:
        return redirect_to(f"/vehicles/{normalized_plate}", error=str(error))
    except Exception:
        return redirect_to(f"/vehicles/{normalized_plate}", error="La date saisie est invalide.")
    return redirect_to(f"/vehicles/{normalized_plate}", success="Événement enregistré.")


@app.post("/events")
def create_event_from_home(
    plate: str = Form(...),
    event_type: str = Form(...),
    event_datetime: str = Form(""),
):
    """Crée un événement depuis l'accueil."""
    normalized_plate = normalize_plate(plate)
    try:
        create_event(
            plate=normalized_plate,
            event_type=event_type,
            event_datetime=parse_event_datetime(event_datetime),
        )
    except ValueError as error:
        return redirect_to("/", error=str(error))
    except Exception:
        return redirect_to("/", error="La date saisie est invalide.")
    return redirect_to("/", success="Événement enregistré.")
