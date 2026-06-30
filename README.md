# Parking Manager

Petite application web en Python pour gerer les entrees et sorties de vehicules dans un parking.

Le projet utilise FastAPI, des templates Jinja2 et des fichiers JSON. Il n'y a pas de base de donnees, donc le code reste assez simple a lire et a modifier.

## Fonctionnalites

- creer un vehicule avec sa plaque, son type et son proprietaire ;
- modifier le type et le proprietaire d'un vehicule ;
- enregistrer une entree ou une sortie ;
- bloquer une entree si le vehicule est deja gare ;
- bloquer une sortie si le vehicule n'est pas dans le parking ;
- voir le statut d'un vehicule ;
- voir l'historique des evenements d'un vehicule ;
- voir les vehicules presents et le taux d'occupation du parking.

## Installation

Il faut avoir Python 3.12 installe. Depuis VSCode ou un terminal, se placer dans le dossier du projet.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Sur Windows, l'activation du venv ressemble plutot a ceci :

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

Les dossiers `vehicles/` et `events/` sont crees automatiquement au demarrage si besoin.

## Donnees

Les vehicules sont enregistres dans `vehicles/`.

Les evenements sont enregistres dans `events/`.

Chaque fichier est au format JSON, ce qui permet de regarder facilement ce qui a ete sauvegarde.
