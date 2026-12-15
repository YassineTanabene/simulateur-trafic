# Simulateur de Trafic Routier (`simu-route-lab-2026`) — Documentation du TP

Documentation de référence du projet Python **Simulateur de Trafic** (`simu-route-lab-2026`, version `1.0.0`), réalisée à partir de l'analyse complète des fichiers présents dans le dépôt. Ce document sert de base méthodologique et technique pour la réalisation d'un prochain TP dans le cadre de la matière **Packaging Python**.

---

## Sommaire

1. [Présentation du TP](#1-présentation-du-tp)
2. [Environnement de travail](#2-environnement-de-travail)
3. [Architecture du projet](#3-architecture-du-projet)
4. [Concepts étudiés](#4-concepts-étudiés)
5. [Implémentation](#5-implémentation)
6. [Configuration](#6-configuration)
7. [Installation et exécution](#7-installation-et-exécution)
8. [Tests et validation](#8-tests-et-validation)
9. [Étapes de réalisation](#9-étapes-de-réalisation)
10. [Difficultés et solutions](#10-difficultés-et-solutions)
11. [Bilan](#11-bilan)

---

## 1. Présentation du TP

### Objectif général

Le projet met en œuvre un **simulateur pédagogique de trafic routier** en Python modélisant l'évolution cinématique de véhicules circulant sur un réseau composé de routes et d'intersections. Au-delà de la simulation fonctionnelle, le TP porte sur l'industrialisation d'un projet Python :

- structuration en package installable selon les standards modernes (`pyproject.toml`, PEP 517 / PEP 621) ;
- rédaction de docstrings complètes, d'annotations de type et de validations d'entrées ;
- mise en place d'une suite de tests automatisés avec `pytest` (cas nominaux, cas limites, exceptions, fixtures et tests paramétrés) ;
- mesure de la couverture de code et profilage d'exécution (`cProfile`) ;
- génération d'archives distribuables (`sdist` et `wheel`) et vérification en environnement virtuel isolé.

### Problématique

Comment transformer un ensemble de scripts et modules applicatifs (`main.py`, `models/`, `core/`, `out/`) en une **bibliothèque Python réutilisable, documentée, testée et distribuable**, tout en conservant :

- la séparation entre le **cœur métier packagé** (`simulateur/`) et l'**application de démonstration** (`main.py` avec chargement JSON, exports CSV/JSON, graphique Matplotlib et carte interactive Folium) ;
- la reproductibilité de l'installation dans un environnement vierge via `pip` et un fichier `pyproject.toml` conforme.

> **Remarque importante sur la structure observée :** le dépôt contient deux implémentations parallèles du domaine routier :
> 1. **Le package distribuable `simulateur/`** (documenté, strictement typé et validé), qui est le seul package inclus dans le build `pyproject.toml`.
> 2. **Les modules applicatifs `models/` + `core/` + `out/` + `exceptions/`**, utilisés par `main.py` et `profilage.py`.

---

## 2. Environnement de travail

Les informations suivantes ont été relevées directement dans les environnements virtuels (`.venv/` et `test_env/`), les fichiers de configuration et les rapports présents dans le projet.

### Système et interpréteur

- **Système d'exploitation :** Windows (commandes PowerShell)
- **Version de Python :** `Python 3.14.3` (relevée dans `.venv/pyvenv.cfg`, `test_env/pyvenv.cfg` et à l'exécution)
- **Compatibilité déclarée dans `pyproject.toml` :** `Python >= 3.10`

### Environnements virtuels présents

| Environnement | Emplacement | Rôle constaté |
|---|---|---|
| Développement / Build | `.venv/` | Environnement principal contenant les outils de packaging, de test et les bibliothèques graphiques |
| Test d'installation isolé | `test_env/` | Environnement vierge utilisé pour tester l'installation depuis un fichier `.whl` |

### Bibliothèques et versions identifiées dans `.venv/`

Relevé effectué via `.venv\Scripts\pip.exe list` :

| Catégorie | Paquet | Version installée | Remarque |
|---|---|---|---|
| **Package du projet** | `traffic-simulator` | `1.0.0` (éditable) | Installé en mode éditable avant le renommage vers `simu-route-lab-2026` dans `pyproject.toml` |
| **Packaging & Build** | `pip` | `26.3` | Gestionnaire de paquets |
| | `build` | `1.6.1` | Construction des archives `.tar.gz` et `.whl` |
| | `twine` | `7.0.0` | Vérification / préparation à la publication d'archives |
| | `packaging` | `26.3` | Utilitaires de versions et métadonnées |
| | `pyproject_hooks` | `1.3.3` | Hooks PEP 517 |
| | `readme_renderer` | `46.0` | Rendu/validation du `README.md` (dépendance de `twine`) |
| **Tests** | `pytest` | `9.2.0` | Framework de tests (`pytest>=9.0` dans `[project.optional-dependencies] dev`) |
| | `pluggy` / `iniconfig` | `1.7.0` / `2.3.1` | Dépendances de `pytest` |
| **Visualisation (`out/`)** | `matplotlib` | `3.11.2` | Tracé de l'évolution des positions (`out/affichage.py`) |
| | `numpy` | `2.5.5` | Dépendance de `matplotlib` |
| | `pillow` | `13.0.0` | Dépendance de `matplotlib` |
| | `folium` | `1.0.0` | Génération de la carte HTML interactive (`out/carte.py`) |
| | `Jinja2` / `branca` / `requests` | `3.1.6` / `0.8.2` / `2.34.2` | Dépendances de `folium` |

### Informations non identifiables ou écarts constatés

- **Outils de couverture et de visualisation de profilage :** les dossiers `htmlcov/`, `htmlcov_tp3/` et le fichier `.coverage` prouvent l'utilisation passée de `coverage` / `pytest-cov`, et `rapport_TP3.md` mentionne la présence de `snakeviz` lors du TP3. Cependant, `coverage`, `pytest-cov` et `snakeviz` **ne figurent pas** dans la liste actuelle des paquets de `.venv/`.
- **`setuptools` et `wheel` :** déclarés dans `[build-system]` de `pyproject.toml` (`setuptools>=68`, `wheel`), ils sont téléchargés par `build` dans des environnements de build isolés et ne sont pas installés directement dans `.venv/`.
- **`Cython` et `Numba` :** absents de `.venv/` et du code source (aucun fichier `.pyx` ni appel à `numba`).
- **`requirements.txt` :** le fichier existe à la racine mais est **totalement vide (0 octet)**.
- **Dépôt Git :** aucun dossier `.git` n'est présent ; l'historique des commits n'est donc pas identifiable (seules les dates de modification des fichiers et les rapports permettent de reconstituer la chronologie).

---

## 3. Architecture du projet

### Arborescence des dossiers et fichiers

```text
simulateur_trafic/
├── pyproject.toml                   # Configuration PEP 517/621 (build setuptools + options pytest)
├── LICENSE                          # Licence MIT
├── VERSION                          # Numéro de version (1.0.0)
├── requirements.txt                 # Fichier vide (0 octet)
├── .gitignore                       # Règles d'exclusion Git
├── main.py                          # Point d'entrée applicatif (chargement JSON, simulation, exports, graphes)
├── profilage.py                     # Script de profilage cProfile sur 1 000 tours
├── profilage.prof                   # Profil binaire généré par cProfile
├── .coverage                        # Base de données de couverture générée par coverage
│
├── simulateur/                      # Package principal distribué par pyproject.toml
│   ├── __init__.py                  # Exporte Vehicule, Route, Simulation et __version__
│   ├── vehicule.py                  # Classe Vehicule avec validation stricte et docstrings
│   ├── route.py                     # Classe Route avec validation stricte et anti-doublon
│   └── simulation.py                # Classe Simulation orchestrant les tours et l'historique
│
├── models/                          # Modèles utilisés par main.py (namespace package sans __init__.py)
│   ├── vehicule.py                  # Classe Vehicule (version légère)
│   ├── route.py                     # Classe Route (version légère)
│   └── reseau.py                    # Classes Intersection et ReseauRoutier
│
├── core/                            # Logique métier utilisée par main.py (sans __init__.py)
│   ├── simulateur.py                # Classe Simulateur (lancer_simulation)
│   └── analyseur.py                 # Classe Analyseur (vitesse moyenne, congestions, temps de parcours)
│
├── exceptions/                      # Exceptions personnalisées (sans __init__.py)
│   └── exceptions_simulateur.py     # SimulationError, ConfigurationError, RouteError
│
├── out/                             # Modules de sortie et artefacts générés
│   ├── affichage.py                 # Graphique Matplotlib (afficher_positions)
│   ├── carte.py                     # Carte interactive Folium (afficher_carte)
│   ├── export.py                    # Exports CSV et JSON (exporter_csv, exporter_json)
│   ├── resultats.csv                # Derniers résultats CSV générés
│   ├── resultats.json               # Derniers résultats JSON générés
│   ├── carte_reseau.html            # Dernière carte interactive générée
│   ├── tp3_resultats.csv            # Copie CSV archivée lors du TP3
│   ├── tp3_resultats.json           # Copie JSON archivée lors du TP3
│   ├── tp3_carte_reseau.html        # Copie HTML archivée lors du TP3
│   └── tp3_positions.png            # Capture graphique archivée lors du TP3
│
├── data/
│   └── config_reseau.json           # Jeu de données JSON (routes A1/B1, 5 véhicules, 3 intersections)
│
├── tests/                           # Suite de tests pytest (137 tests au total)
│   ├── __init__.py                  # Marqueur de package de tests
│   ├── conftest.py                  # Fixtures partagées (route_valide, vehicule_valide)
│   ├── test_vehicule.py             # 35 tests sur simulateur.vehicule.Vehicule
│   ├── test_route.py                # 41 tests sur simulateur.route.Route (+ fixtures models)
│   ├── test_simulation.py           # 34 tests sur simulateur.simulation.Simulation
│   ├── test_simulateur.py           # 5 tests sur core.simulateur.Simulateur (unittest + pytest)
│   ├── test_analyseur.py            # 5 tests sur core.analyseur.Analyseur
│   ├── test_chargement.py           # 4 tests sur main.charger_reseau
│   ├── test_export.py               # 5 tests sur out.export
│   ├── test_affichage.py            # 3 tests sur out.affichage (avec monkeypatch)
│   └── test_carte.py                # 5 tests sur out.carte
│
├── dist/                            # Archives distribuables construites (simu-route-lab-2026)
│   ├── simu_route_lab_2026-1.0.0-py3-none-any.whl
│   └── simu_route_lab_2026-1.0.0.tar.gz
│
├── simu_route_lab_2026.egg-info/    # Métadonnées du dernier nom de package configuré
├── traffic_simulator.egg-info/      # Métadonnées d'un nom intermédiaire du package
├── simulateur_trafic.egg-info/      # Métadonnées du nom initial du package (TP2)
│
├── htmlcov/                         # Rapport de couverture HTML initial (85 %)
├── htmlcov_tp3/                     # Rapport de couverture HTML TP3 (84 %)
├── captures_rapport/                # Image positions_simulation.png pour le rapport TP3
├── qa_tp3/                          # Dossier vide (aucun fichier à l'intérieur)
├── .pytest-tmp-tp3/                 # Dossier temporaire pytest généré lors du TP3
├── .venv/                           # Environnement virtuel principal
├── test_env/                        # Environnement virtuel de test d'installation wheel
│
├── REPORT_TESTS.md                  # Rapport d'exécution des tests du TP2
├── rapport_TP3.md                   # Compte rendu technique du TP3
└── Compte_Rendu_TP2_Mohamed_Yassine_Tanabene.pdf  # Compte rendu PDF (voir remarque en section 10)
```

> **Note :** Les dossiers `models/`, `core/`, `out/` et `exceptions/` ne contiennent pas de fichier `__init__.py` et reposent sur le mécanisme des *namespace packages* implicites (PEP 420) lors d'une exécution depuis la racine. Seuls `simulateur/` et `tests/` possèdent un `__init__.py`.

---

## 4. Concepts étudiés

Ce TP mobilise les notions fondamentales du **Packaging Python** et de la qualité logicielle associée :

1. **Standardisation par `pyproject.toml` (PEP 517, PEP 518, PEP 621)** :
   - Déclaration du système de build (`[build-system]` avec `setuptools>=68`, `wheel` et backend `setuptools.build_meta`).
   - Déclaration centralisée des métadonnées du projet (`[project]` : `name`, `version`, `description`, `readme`, `requires-python`, `license`, `authors`, `keywords`).
   - Séparation entre dépendances d'exécution (`dependencies`) et dépendances optionnelles de développement (`[project.optional-dependencies] dev`).
2. **Découverte et périmètre des packages (`[tool.setuptools.packages.find]`)** :
   - Restriction explicite du contenu packagé via `include = ["simulateur*"]`, ce qui empêche d'embarquer les scripts applicatifs (`main.py`, `models/`, `core/`, `out/`) dans le `.whl`.
3. **API publique et fichier `__init__.py`** :
   - Exposition contrôlée des symboles publics via `__all__ = ["Vehicule", "Route", "Simulation"]` et métadonnées de module (`__version__`, `__author__`).
4. **Formats de distribution Python (`sdist` vs `wheel`)** :
   - Archive source `.tar.gz` (`sdist`) contenant les sources, tests, `pyproject.toml`, `LICENSE` et `README.md`.
   - Archive binaire `.whl` (`py3-none-any` pour du Python pur multiplateforme) ne contenant que le package `simulateur/` et les métadonnées `.dist-info`.
5. **Installation éditable et environnements isolés** :
   - Installation en mode développement (`pip install -e ".[dev]"`) pour tester directement les modifications locales.
   - Validation de l'installation dans un environnement virtuel séparé (`test_env/`) à partir d'un fichier `.whl`.
6. **Documentation et contrats d'interface** :
   - Docstrings détaillées (sections `Attributes`, `Args`, `Returns`, `Raises`, `Examples` au format NumPy/Google dans `simulateur/`), annotations de type (`from __future__ import annotations`, `TYPE_CHECKING`) et validation défensive (`TypeError`, `ValueError`).
7. **Tests automatisés, couverture et profilage** :
   - Configuration intégrée de `pytest` dans `pyproject.toml` (`[tool.pytest.ini_options]`).
   - Utilisation de fixtures (`conftest.py`, `tmp_path`, `monkeypatch`, `capsys`) et de tests paramétrés (`@pytest.mark.parametrize`).
   - Distinction entre **couverture de code** (lignes exécutées par les tests) et **profilage** (`cProfile` / `pstats` pour mesurer le temps CPU).

---

## 5. Implémentation

### 5.1 Le package distribuable `simulateur/`

Ce package est conçu pour être importé en tant que bibliothèque autonome.

- **`simulateur/__init__.py`** :
  - Importe et réexporte `Vehicule`, `Route` et `Simulation` via `__all__`.
  - Définit `__version__ = "1.0.0"` et `__author__ = "TP2 - Documentation et tests unitaires"`.
- **`simulateur/vehicule.py`** :
  - Classe `Vehicule(identifiant: str, position: float = 0.0, vitesse: float = 0.0, route_actuelle=None)` :
    - Valide strictement les types (`str` pour `identifiant`, `int | float` pour `position` et `vitesse`) et les valeurs (`identifiant.strip()` non vide, `position >= 0`, `vitesse >= 0`).
    - Méthode `avancer(delta_t: float)` : valide `delta_t` (`TypeError` / `ValueError`), met à jour la position selon `self.position += self.vitesse * delta_t / 3600`, et borne la position à `self.route_actuelle.longueur` si le véhicule est affecté à une route.
    - Méthode `changer_de_route(nouvelle_route)` : retire le véhicule de sa route actuelle, réinitialise `position = 0.0` et l'ajoute à `nouvelle_route` si elle n'est pas `None`.
    - Implémente `__repr__` et `__str__`.
- **`simulateur/route.py`** :
  - Classe `Route(nom: str, longueur: float, limite_vitesse: float)` :
    - Valide `nom` (chaîne non vide), `longueur > 0` et `limite_vitesse > 0`.
    - Méthode `ajouter_vehicule(vehicule: Vehicule)` : vérifie le type avec `isinstance`, évite les doublons par identité (`vehicule not in self.vehicules`), affecte `vehicule.route_actuelle = self` et borne la position du véhicule à `self.longueur`.
    - Méthode `mettre_a_jour_vehicules(delta_t: float)` : valide `delta_t` puis appelle `vehicule.avancer(delta_t)` sur une copie de la liste (`self.vehicules[:]`).
    - *Note métier :* `limite_vitesse` est enregistrée en tant qu'attribut mais ne bride pas la vitesse de déplacement des véhicules.
- **`simulateur/simulation.py`** :
  - Classe `Simulation(routes: list[Route])` :
    - Vérifie que `routes` est une `list` ne contenant que des instances de `Route`.
    - Méthode `lancer(n_tours: int, delta_t: float)` : valide `n_tours` (`int >= 0`) et `delta_t` (`int | float >= 0`), réinitialise `self.historique`, exécute les `n_tours` mises à jour et enregistre à chaque tour un dictionnaire `{"tour": tour, "vehicules": [...]}` contenant `identifiant`, `position`, `vitesse` et `route`.

### 5.2 Les modules applicatifs (`models/`, `core/`, `out/`, `exceptions/`)

Ces modules constituent l'application complète exécutée par `main.py` et `profilage.py` :

- **`models/vehicule.py` et `models/route.py`** : versions simplifiées de `Vehicule` et `Route` sans validation complète des types (seuls `delta_t < 0` dans `Vehicule.avancer` et `longueur <= 0` / `limite_vitesse <= 0` dans `Route.__init__` lèvent `ValueError`, sans `__repr__`).
- **`models/reseau.py`** :
  - `Intersection(nom, routes, positions=None)` : représente un nœud reliant plusieurs routes et leurs positions respectives.
  - `ReseauRoutier` : gère les listes `routes` et `intersections` sans doublons, orchestre `simuler_trafic(delta_t)` et affiche l'état du réseau via `afficher_etat()`.
- **`core/simulateur.py`** :
  - `Simulateur(reseau)` : méthode `lancer_simulation(n_tours, delta_t, afficher=True)` vérifiant que `n_tours >= 0` et `delta_t >= 0` (`ValueError`), appelant `self.reseau.simuler_trafic(delta_t)` et construisant `self.historique`.
- **`core/analyseur.py`** :
  - `Analyseur(reseau)` :
    - `calculer_vitesse_moyenne()` : moyenne des vitesses des véhicules du réseau (`0.0` si aucun véhicule).
    - `detecter_congestions()` : compare `len(route.vehicules)` à `capacite_estimee = max(1, int(route.longueur * 5))`.
    - `calculer_temps_parcours(route)` : calcule `(route.longueur / route.limite_vitesse) * 60` en minutes (`0.0` si `limite_vitesse <= 0`).
    - `afficher_statistiques()` : affiche le récapitulatif dans le terminal.
- **`exceptions/exceptions_simulateur.py`** :
  - Définit trois classes d'exceptions personnalisées : `SimulationError(Exception)`, `ConfigurationError(SimulationError)` et `RouteError(SimulationError)`.
  - *État constaté :* aucune de ces trois classes n'est actuellement importée ni levée par les autres modules du projet.
- **`out/export.py`** :
  - `exporter_json(historique, fichier="out/resultats.json")` et `exporter_csv(historique, fichier="out/resultats.csv")` : créent les dossiers parents avec `Path.mkdir(parents=True, exist_ok=True)` et écrivent les résultats tour par tour.
- **`out/affichage.py`** :
  - `afficher_positions(historique)` : trace l'évolution de la position de chaque véhicule avec `matplotlib.pyplot` et ouvre la fenêtre graphique bloquante (`plt.show()`).
- **`out/carte.py`** :
  - `afficher_carte(reseau, fichier="out/carte_reseau.html")` : génère une carte Folium centrée sur `[36.807, 10.200]` (tuiles `CartoDB positron`) avec géométries codées en dur pour les routes `A1` et `B1` et les intersections `I1`, `I2`, `I3`, interpolation linéaire de la position des véhicules et légende HTML intégrée.

### 5.3 Points d'entrée (`main.py` et `profilage.py`)

- **`main.py`** :
  - `charger_reseau(fichier_config)` : lit le JSON, intercepte `FileNotFoundError`, `json.JSONDecodeError` (converti en `ValueError`), `KeyError` (converti en `ValueError`), et vérifie que chaque route référencée dans `intersections` ou `vehicules` existe bien.
  - `main()` : charge `data/config_reseau.json`, lance `Simulateur(reseau).lancer_simulation(n_tours=10, delta_t=60)`, affiche les statistiques via `Analyseur`, exporte `out/resultats.csv` et `out/resultats.json`, affiche le graphique Matplotlib et génère `out/carte_reseau.html`.
- **`profilage.py`** :
  - Exécute `charger_reseau("data/config_reseau.json")`, simule **1 000 tours** (`delta_t=60`, `afficher=False`) sous `cProfile.Profile()`, affiche les 20 fonctions les plus coûteuses triées par `cumulative` et enregistre le résultat binaire dans `profilage.prof`.

---

## 6. Configuration

### `pyproject.toml`

Fichier central de configuration du packaging et des tests :

```toml
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "simu-route-lab-2026"
version = "1.0.0"
description = "Package Python de simulation de trafic routier"
readme = "README.md"
requires-python = ">=3.10"
license = { file = "LICENSE" }
authors = [
    { name = "Mohamed Yassine Tanabene" }
]
keywords = ["simulation", "trafic", "vehicules", "reseau routier"]

dependencies = []

[project.optional-dependencies]
dev = [
    "pytest>=9.0"
]

[tool.setuptools.packages.find]
where = ["."]
include = ["simulateur*"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v"
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
```

Points clés à retenir pour le prochain TP :
- `dependencies = []` : le package `simulateur` n'a aucune dépendance externe, mais `main.py` et une partie de `tests/` dépendent de `matplotlib` et `folium`.
- `[tool.setuptools.packages.find]` restreint explicitement la distribution au dossier `simulateur*`.
- `[tool.pytest.ini_options]` configure automatiquement la découverte des tests dans `tests/` avec l'option `-v`.

### `data/config_reseau.json`

Décrit le réseau routier de démonstration chargé par `main.py` et `profilage.py` :
- **2 routes :** `A1` (10 km, limite 90 km/h) et `B1` (15 km, limite 70 km/h) ;
- **5 véhicules :** `V001` (pos. 0, 20 km/h, `A1`), `V002` (pos. 2, 30 km/h, `A1`), `V003` (pos. 5, 50 km/h, `B1`), `V004` (pos. 4, 40 km/h, `A1`), `V005` (pos. 8, 60 km/h, `B1`) ;
- **3 intersections :** `I1`, `I2`, `I3` reliant `A1` et `B1` à différentes positions kilométriques.

### Autres fichiers de configuration et métadonnées

- **`VERSION`** : contient `1.0.0`.
- **`LICENSE`** : licence MIT (`Copyright (c) 2026 TP2 - Documentation et tests unitaires [Auteur à compléter]`).
- **`.gitignore`** : ignore `__pycache__/`, `*.py[cod]`, `*.egg-info/`, `dist/`, `build/`, `.venv/`, `venv/`, `env/`, `.pytest_cache/`, `out/resultats.csv`, `out/resultats.json`, `out/carte_reseau.html` et dossiers IDE.
- **`requirements.txt`** : vide (non utilisé, remplacé par `pyproject.toml`).
- **Dossiers `*.egg-info/`** : le dépôt conserve trois dossiers de métadonnées issus des changements successifs du champ `name` dans `pyproject.toml` : `simulateur_trafic.egg-info/`, `traffic_simulator.egg-info/` et `simu_route_lab_2026.egg-info/`.

---

## 7. Installation et exécution

### 1. Création et activation de l'environnement virtuel (Windows PowerShell)

```powershell
cd "c:\TERMINAL\Tech de dev librairies\TP2\simulateur_trafic"

# Créer un environnement virtuel si nécessaire
python -m venv .venv

# Activer l'environnement virtuel
.\.venv\Scripts\Activate.ps1
```

### 2. Installation du package en mode éditable et des dépendances

```powershell
# Installer le package courant (simu-route-lab-2026) et pytest (extra [dev])
python -m pip install -e ".[dev]"

# Installer les dépendances nécessaires à main.py, test_affichage.py et test_carte.py
python -m pip install matplotlib folium
```

> Pour utiliser la mesure de couverture et SnakeViz (non présents actuellement dans `.venv/`), installer :
> ```powershell
> python -m pip install pytest-cov coverage snakeviz
> ```

### 3. Construction et vérification des archives de distribution

Les paquets `build` (`1.6.1`) et `twine` (`7.0.0`) sont présents dans `.venv/`. Les archives dans `dist/` correspondent à la configuration actuelle (`simu-route-lab-2026` 1.0.0) :

```powershell
# Construire le sdist (.tar.gz) et le wheel (.whl) dans dist/
python -m build

# Vérifier la validité des métadonnées et du README des archives générées
python -m twine check dist/*
```

Pour tester l'installation du wheel dans un environnement virtuel isolé (comme `test_env/`) :

```powershell
python -m venv test_env
.\test_env\Scripts\python.exe -m pip install dist\simu_route_lab_2026-1.0.0-py3-none-any.whl
.\test_env\Scripts\python.exe -c "import simulateur; print(simulateur.__version__)"
```

### 4. Utilisation du package `simulateur` en Python

Exemple issu de `simulateur/__init__.py` :

```python
from simulateur.vehicule import Vehicule
from simulateur.route import Route
from simulateur.simulation import Simulation

v = Vehicule("V1", position=0.0, vitesse=90.0)
r = Route("A1", longueur=10.0, limite_vitesse=90.0)
r.ajouter_vehicule(v)

sim = Simulation([r])
historique = sim.lancer(n_tours=1, delta_t=3600)
print(round(v.position, 2))  # 10.0 (borné à la longueur de la route)
```

### 5. Exécution du programme principal (`main.py`)

```powershell
python main.py
```

Déroulement de `main.py` :
1. Charge `data/config_reseau.json` (2 routes, 3 intersections, 5 véhicules).
2. Exécute 10 tours avec un pas `delta_t = 60` secondes.
3. Affiche l'état tour par tour et les statistiques finales dans le terminal (`Vitesse moyenne : 40.00 km/h`, aucune congestion détectée, temps estimés : `A1 : 6.67 minutes`, `B1 : 12.86 minutes` d'après `rapport_TP3.md`).
4. Exporte `out/resultats.csv` (51 lignes : en-tête + 10 tours × 5 véhicules) et `out/resultats.json`.
5. Ouvre la fenêtre graphique Matplotlib (bloquante jusqu'à fermeture).
6. Génère `out/carte_reseau.html`.

### 6. Exécution du profilage (`profilage.py`)

```powershell
python profilage.py
```

Génère/écrase `profilage.prof` et affiche les 20 fonctions les plus coûteuses. Pour inspecter un fichier `.prof` existant directement avec Python sans SnakeViz :

```powershell
python -c "import pstats; s = pstats.Stats('profilage.prof'); s.sort_stats('cumulative').print_stats(15)"
```

---

## 8. Tests et validation

### Suite de tests `pytest`

L'exécution vérifiée de la suite dans `.venv/` avec `.\.venv\Scripts\python.exe -m pytest` donne **137 tests collectés, 137 passés, 0 échec** et **7 avertissements** :

| Fichier de test | Cible testée | Nombre de tests | Techniques utilisées |
|---|---|---|---|
| `tests/test_vehicule.py` | `simulateur.vehicule.Vehicule` | 35 | Fixtures locales, validations `TypeError`/`ValueError`, fixture `vehicule_valide` (`conftest.py`) |
| `tests/test_route.py` | `simulateur.route.Route` | 41 | Fixtures locales + `conftest.py`, `@pytest.mark.parametrize` (5 cas) |
| `tests/test_simulation.py` | `simulateur.simulation.Simulation` | 34 | Fixtures, vérification structure historique et bornage |
| `tests/test_simulateur.py` | `core.simulateur.Simulateur` | 5 | 3 méthodes `unittest.TestCase` + 2 tests `pytest` avec `FauxReseau` |
| `tests/test_analyseur.py` | `core.analyseur.Analyseur` | 5 | `FauxReseau`, calcul vitesse moyenne, temps de parcours, congestion |
| `tests/test_chargement.py` | `main.charger_reseau` | 4 | `tmp_path`, `FileNotFoundError`, `ValueError` |
| `tests/test_export.py` | `out.export` | 5 | `tmp_path`, relecture JSON/CSV, création de sous-dossiers |
| `tests/test_affichage.py` | `out.affichage` | 3 | `monkeypatch` sur `plt.plot`/`plt.show`, `capsys` |
| `tests/test_carte.py` | `out.carte` | 5 | `tmp_path`, `SimpleNamespace`, vérification contenu HTML |
| **Total** | | **137** | **137 passés** (vérifié dans `.venv/`) |

Commandes de test :

```powershell
# Exécuter toute la suite (option -v déjà active dans pyproject.toml)
python -m pytest

# Exécuter uniquement les tests du package distribuable simulateur/
python -m pytest tests/test_vehicule.py tests/test_route.py tests/test_simulation.py

# Contourner un éventuel blocage du dossier temporaire Windows
python -m pytest --basetemp=.pytest-tmp-tp3
```

*Avertissements observés lors de l'exécution complète :*
- 2 `UserWarning` Matplotlib dans `test_affichage.py` (`No artists with labels found to put in legend`, car `plt.plot` est remplacé par un mock via `monkeypatch`).
- 5 `UserWarning` Folium dans `test_carte.py` (`CartoDB tiles now require an API key`).

### Couverture de code (artefacts `htmlcov/` et `htmlcov_tp3/`)

Deux rapports HTML ont été générés antérieurement sur les modules applicatifs (`core/`, `models/`, `out/`, puis `exceptions/`) :

- **`htmlcov/`** : **85 %** (`169 / 198` instructions couvertes, `29` manquantes).
- **`htmlcov_tp3/`** : **84 %** (`172 / 204` instructions couvertes, `32` manquantes) :
  - `core/simulateur.py` : `100 %` (`21/21`)
  - `out/affichage.py` : `100 %` (`22/22`)
  - `out/carte.py` : `100 %` (`34/34`)
  - `out/export.py` : `100 %` (`20/20`)
  - `models/route.py` : `86 %` (`18/21`)
  - `models/reseau.py` : `77 %` (`23/30`)
  - `models/vehicule.py` : `68 %` (`15/22`, notamment `changer_de_route` non testée)
  - `core/analyseur.py` : `61 %` (`19/31`, notamment `afficher_statistiques` non testée)
  - `exceptions/exceptions_simulateur.py` : `0 %` (`0/3`, classes non levées)

> Le package `simulateur/` n'apparaît pas dans les rapports `htmlcov/` et `htmlcov_tp3/`, la mesure ayant ciblé `core`, `models`, `out` et `exceptions`.

### Profilage (`profilage.prof`)

Inspection de `profilage.prof` via `pstats` (simulation de 1 000 tours sans affichage) :
- **14 104 appels de fonctions en ~0,007 seconde** ;
- principaux coûts cumulatifs : `profilage.py:10(execution)` (`0,007 s`), `Simulateur.lancer_simulation` (`0,006 s`), `ReseauRoutier.simuler_trafic` (`0,005 s`, 1 000 appels), `Route.mettre_a_jour_vehicules` (`0,004 s`, 2 000 appels), `Vehicule.avancer` (`0,003 s`, 5 000 appels).

### Validation des archives dans `dist/`

Inspection réelle des archives générées le 20/11/2026 :
- `dist/simu_route_lab_2026-1.0.0-py3-none-any.whl` contient uniquement `simulateur/__init__.py`, `route.py`, `simulation.py`, `vehicule.py` et les métadonnées `simu_route_lab_2026-1.0.0.dist-info/` (dont `licenses/LICENSE`).
- `dist/simu_route_lab_2026-1.0.0.tar.gz` contient `pyproject.toml`, `LICENSE`, `README.md`, `setup.cfg`, `PKG-INFO`, `simu_route_lab_2026.egg-info/`, `simulateur/` et `tests/`.
- `test_env/` contient `traffic-simulator 1.0.0` installé depuis une archive wheel antérieure (`dist/traffic_simulator-1.0.0-py3-none-any.whl` référencée dans `direct_url.json`), démontrant une validation d'installation en environnement isolé avant le renommage final en `simu-route-lab-2026`.
- Aucune preuve locale (fichier `.pypirc` ou journal de commande) ne permet de confirmer si une publication vers PyPI ou TestPyPI via `twine upload` a effectivement eu lieu.

---

## 9. Étapes de réalisation

Reconstitution chronologique basée sur les horodatages des fichiers, les `.egg-info`, `REPORT_TESTS.md` et `rapport_TP3.md` :

1. **Initialisation du projet (09/10/2026)** : création de la base du projet (`requirements.txt` initialement vide).
2. **Développement applicatif et TP2 — Documentation, tests unitaires et premier packaging (23/10/2026)** :
   - Implémentation des modules applicatifs `models/`, `core/`, `data/config_reseau.json` et `tests/test_simulateur.py`.
   - Création du package structuré `simulateur/` (`__init__.py`, `vehicule.py`, `route.py`, `simulation.py`) avec validation stricte des entrées et docstrings complètes.
   - Rédaction de 100 tests unitaires dans `test_vehicule.py`, `test_route.py` et `test_simulation.py` (103 tests au total avec `test_simulateur.py`).
   - Mise en place du packaging initial (`pyproject.toml` sous le nom `simulateur-trafic`, `LICENSE`, `VERSION`, `.gitignore`, `simulateur_trafic.egg-info/`) et rédaction de `REPORT_TESTS.md`.
3. **TP3 — Tests avancés, couverture et profilage (06/11/2026)** :
   - Ajout de `exceptions/exceptions_simulateur.py`, `tests/conftest.py`, `test_analyseur.py`, `test_chargement.py`, `test_export.py`, `test_affichage.py`, `test_carte.py` et de tests paramétrés/d'exceptions supplémentaires (montée à 137 tests).
   - Mesure de couverture (`htmlcov/` à 85 %, puis `htmlcov_tp3/` à 84 %).
   - Création de `profilage.py` et génération de `profilage.prof` sur 1 000 tours avec `cProfile`.
   - Exécution de `main.py` et archivage des résultats (`out/tp3_*`, `captures_rapport/positions_simulation.png`, `rapport_TP3.md`).
4. **Finalisation documentation (16/11/2026)** : mise à jour de `.coverage`, rédaction du guide `README.md` et export de `Compte_Rendu_TP2_Mohamed_Yassine_Tanabene.pdf`.
5. **Packaging de distribution et test en environnement isolé (20/11/2026)** :
   - Mise à jour de `pyproject.toml` (`name = "traffic-simulator"`, installation éditable dans `.venv/`, génération du wheel et test d'installation dans `test_env/`).
   - Renommage final du package en `simu-route-lab-2026` dans `pyproject.toml` et génération dans `dist/` de `simu_route_lab_2026-1.0.0-py3-none-any.whl` et `simu_route_lab_2026-1.0.0.tar.gz`.

---

## 10. Difficultés et solutions

| Difficulté / Anomalie identifiée | Cause constatée | Solution appliquée ou état actuel |
|---|---|---|
| **Erreur `BackendUnavailable` lors de `pip install -e ".[dev]"`** (`REPORT_TESTS.md`) | `build-backend = "setuptools.backends.legacy:build"` inexistant dans `setuptools` | Remplacé par `build-backend = "setuptools.build_meta"` dans `pyproject.toml`. |
| **Absence de validation des types dans les modèles initiaux** (`REPORT_TESTS.md`) | `models/vehicule.py` et `models/route.py` ne vérifiaient ni les types ni `delta_t` dans `mettre_a_jour_vehicules` | Validation complète (`TypeError` / `ValueError`) implémentée dans le package `simulateur/`. |
| **Blocage du dossier temporaire Windows par pytest en sandbox** (`rapport_TP3.md`) | Droits d'accès au répertoire temporaire par défaut sous Windows | Exécution relancée avec `--basetemp=.pytest-tmp-tp3`. |
| **Refus d'ouverture des fichiers locaux `file://` dans le navigateur** (`rapport_TP3.md`) | Politique de sécurité URL empêchant l'ouverture directe de `htmlcov_tp3/index.html`, `out/carte_reseau.html` et SnakeViz | Vérification textuelle du HTML et des statistiques en terminal ; non contourné. |
| **Coexistence de deux implémentations (`simulateur/` vs `models/`+`core/`+`out/`)** | `pyproject.toml` ne package que `simulateur*`, alors que `main.py` et `conftest.py` importent `models/`, `core/` et `out/` | À unifier dans un futur TP ; à noter que `tests/test_route.py` passe car `models.route.Route.ajouter_vehicule` n'effectue pas de contrôle `isinstance`. |
| **Dépendances de `main.py` absentes de `pyproject.toml`** | `matplotlib` et `folium` ne figurent pas dans `dependencies` | Installation manuelle requise (`pip install matplotlib folium`) pour `main.py`, `test_affichage.py` et `test_carte.py`. |
| **Désynchronisation des noms de package après renommages** | Passage successif de `simulateur-trafic` à `traffic-simulator` puis `simu-route-lab-2026` | Trois dossiers `.egg-info` coexistent à la racine ; `.venv/` et `test_env/` contiennent encore `traffic-simulator` tandis que `dist/` contient `simu_route_lab_2026`. |
| **Classes d'exceptions inutilisées et couverture nulle** | `exceptions/exceptions_simulateur.py` défini mais jamais importé | Reste à intégrer dans le code métier (0 % de couverture actuellement). |
| **Divergence du PDF `Compte_Rendu_TP2_Mohamed_Yassine_Tanabene.pdf`** | Ce PDF décrit une autre variante du projet (8 routes, 30 véhicules, 30 tests, sans dossier `simulateur/`) | Ne pas utiliser ce PDF comme référence technique pour le code présent dans ce workspace. |

---

## 11. Bilan

Ce TP a permis de mettre en pratique l'ensemble du cycle de **Packaging et de qualité logicielle en Python** sur un cas concret :

- **Maîtrise de `pyproject.toml` (PEP 517 / PEP 621) :** configuration du backend `setuptools.build_meta`, métadonnées, extras `[dev]`, filtrage des packages (`include = ["simulateur*"]`) et options `pytest`.
- **Conception d'une bibliothèque propre (`simulateur/`) :** exposition d'API via `__init__.py` et `__all__`, typage statique, docstrings normalisées et programmation défensive (`TypeError`, `ValueError`).
- **Stratégie de test et d'assurance qualité :** rédaction et organisation de 137 tests `pytest` (unitaires, paramétrés, isolation par `tmp_path`, simulation par `monkeypatch`), distinction claire entre **couverture de code** (`coverage`) et **profilage CPU** (`cProfile`).
- **Distribution et vérification :** construction d'archives `.whl` et `.tar.gz` avec `build`, vérification avec `twine`, et validation de l'installation dans un environnement virtuel isolé (`test_env/`).

### Pistes d'amélioration identifiées pour le prochain TP

1. **Unifier l'architecture** en faisant reposer `main.py`, `core/` et `out/` sur le package `simulateur/` (ou en intégrant `models/`, `core/`, `out/` et `exceptions/` dans un package unique sous `src/`).
2. **Déclarer les dépendances applicatives ou optionnelles** (`matplotlib`, `folium`, `pytest-cov`) dans `pyproject.toml` (par exemple sous `[project.optional-dependencies]`).
3. **Nettoyer les artefacts de renommage** (`simulateur_trafic.egg-info/`, `traffic_simulator.egg-info/`) et réinstaller `simu-route-lab-2026` proprement dans `.venv/` et `test_env/`.
4. **Exploiter `exceptions/exceptions_simulateur.py`** dans le chargement de configuration et les validations métier, et supprimer ou compléter le dossier vide `qa_tp3/`.
