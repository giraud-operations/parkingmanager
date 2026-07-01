# Parking Manager

Petite application web en Python pour gérer les entrées et sorties de véhicules dans un parking.

Le projet utilise FastAPI, des templates Jinja2 et des fichiers JSON. Il n'y a pas de base de données, donc le code reste assez simple à lire et à modifier.

## Fonctionnalités

- créer un véhicule avec sa plaque, son type et son propriétaire ;
- modifier le type et le propriétaire d'un véhicule ;
- enregistrer une entrée ou une sortie ;
- bloquer une entrée si le véhicule est déjà garé ;
- bloquer une sortie si le véhicule n'est pas dans le parking ;
- voir le statut d'un véhicule ;
- voir l'historique des événements d'un véhicule ;
- voir les véhicules présents et le taux d'occupation du parking.

## Installation

Il faut avoir Python 3.12 installé. Depuis VSCode ou un terminal, se placer dans le dossier du projet.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Sur Windows, l'activation du venv ressemble plutôt à ceci :

```bash
.venv\Scripts\activate
```

## Lancement

```bash
uvicorn app.main:app --reload
```

Ensuite ouvrir :

```text
http://127.0.0.1:8000
```

## Structure

```text
app/
├── main.py
├── constants.py
├── models.py
├── storage.py
├── services.py
├── templates/
└── static/
events/
vehicles/
README.md
requirements.txt
```

Les dossiers `vehicles/` et `events/` sont créés automatiquement au démarrage si besoin.

## Données

Les véhicules sont enregistrés dans `vehicles/`.

Les événements sont enregistrés dans `events/`.

Chaque fichier est au format JSON, ce qui permet de regarder facilement ce qui a été sauvegardé.
