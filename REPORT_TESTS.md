# Rapport d'exécution des tests – TP2 Simulateur de Trafic

## Informations d'exécution

| Paramètre          | Valeur                                      |
|--------------------|---------------------------------------------|
| Date d'exécution   | 23 octobre 2026, 09h42 (heure locale)       |
| Python             | 3.14.3 (Windows)                            |
| pytest             | 9.1.1                                       |
| Répertoire racine  | `c:\TERMINAL\Tech de dev librairies\TP2\simulateur_trafic` |
| Configuration      | `pyproject.toml`                            |

---

## Commandes exécutées

### Installation du package

```powershell
python -m pip install -e ".[dev]"
# Résultat : Successfully installed simulateur-trafic-1.0.0
```

### Suite complète

```powershell
python -m pytest tests/test_vehicule.py tests/test_route.py tests/test_simulation.py -v
# Résultat : 100 passed in 0.24s

# Suite complète incluant les tests historiques (103 tests au total) :
python -m pytest -v
# Résultat : 103 passed in 0.09s
```

### Tests par module

```powershell
python -m pytest tests/test_vehicule.py -v
# Résultat : 34 passed in 0.04s

python -m pytest tests/test_route.py -v
# Résultat : 32 passed in 0.03s

python -m pytest tests/test_simulation.py -v
# Résultat : 34 passed in 0.04s
```

### Vérification des imports et de l'exemple README

```powershell
python -c "import simulateur; print(simulateur.__version__)"
# Résultat : 1.0.0

python verify_readme.py
# Résultat : 5 lignes de résultats, position finale 5.00 km (conforme)
```

---

## Résultat des tests

| Module                   | Collectés | Passés | Échoués | Ignorés |
|--------------------------|-----------|--------|---------|---------|
| `test_vehicule.py`       | 34        | 34     | 0       | 0       |
| `test_route.py`          | 32        | 32     | 0       | 0       |
| `test_simulation.py`     | 34        | 34     | 0       | 0       |
| **TOTAL**                | **100**   | **100**| **0**   | **0**   |

> ✅ **100 tests passés, 0 échoué, 0 ignoré.**

---

## Catégories couvertes

### `test_vehicule.py` – 34 tests

| Classe de test             | Catégorie                         | Nbre |
|----------------------------|-----------------------------------|------|
| `TestCreationValide`       | Création valide                   | 7    |
| `TestAvancerNormal`        | Déplacement nominal + formule     | 6    |
| `TestCasLimites`           | Cas limites (durée/vitesse nulle, bornage) | 6 |
| `TestValidationIdentifiant`| Paramètres invalides – identifiant| 4    |
| `TestValidationPosition`   | Paramètres invalides – position   | 3    |
| `TestValidationVitesse`    | Paramètres invalides – vitesse    | 3    |
| `TestValidationAvancer`    | Paramètres invalides – delta_t    | 3    |
| `TestRepresentations`      | `__str__` / `__repr__`            | 2    |

### `test_route.py` – 32 tests

| Classe de test             | Catégorie                           | Nbre |
|----------------------------|-------------------------------------|------|
| `TestCreationValide`       | Création valide                     | 4    |
| `TestValidationsCreation`  | Paramètres invalides (nom, longueur, limite) | 10 |
| `TestAjoutVehicule`        | Ajout de véhicules, doublons, bornage| 6   |
| `TestMettreAJourVehicules` | Mise à jour, route vide, bornage    | 8    |
| `TestCoherenceCollection`  | Cohérence de la collection          | 2    |
| `TestRepresentations`      | `__str__` / `__repr__`              | 2    |

### `test_simulation.py` – 34 tests

| Classe de test           | Catégorie                            | Nbre |
|--------------------------|--------------------------------------|------|
| `TestCreationValide`     | Création valide et types invalides   | 4    |
| `TestNombreTours`        | n_tours (0, positif, négatif, types) | 8    |
| `TestDeltaT`             | delta_t (nul, négatif, types)        | 4    |
| `TestEvolutionPositions` | Évolution, bornage, multi-routes     | 7    |
| `TestRouteVide`          | Route/réseau vide                    | 3    |
| `TestHistorique`         | Cohérence de l'historique            | 8    |

---

## Anomalies détectées et corrections apportées

### Anomalie 1 – Backend setuptools incorrect dans `pyproject.toml`

- **Cause :** La valeur `build-backend = "setuptools.backends.legacy:build"` n'existe pas
  dans la version de setuptools installée.
- **Symptôme :** `pip install -e ".[dev]"` levait une erreur
  `BackendUnavailable: Cannot import 'setuptools.backends.legacy'`.
- **Correction :** Remplacement par `build-backend = "setuptools.build_meta"` (valeur standard).
- **Statut :** ✅ Corrigé – installation réussie après correction.

### Anomalie 2 – Absence de validation des types dans le code original

- **Cause :** Le code d'origine (`models/vehicule.py`, `models/route.py`) ne validait pas
  les types des paramètres (position, vitesse, delta_t), uniquement les valeurs négatives.
- **Correction :** Le nouveau package `simulateur/` implémente une validation complète
  (type + valeur) avec `TypeError` et `ValueError` explicites, conformément au contrat
  fonctionnel du cahier des charges.
- **Statut :** ✅ Corrigé dans les trois modules.

### Anomalie 3 – Absence de validation dans `mettre_a_jour_vehicules()`

- **Cause :** Le code d'origine de `Route.mettre_a_jour_vehicules()` ne validait pas
  `delta_t` avant de le transmettre à `vehicule.avancer()`.
- **Correction :** Validation ajoutée dans `Route.mettre_a_jour_vehicules()` pour
  lever `TypeError` et `ValueError` en amont.
- **Statut :** ✅ Corrigé.

---

## Points non vérifiés / limites restantes

1. **Limite de vitesse non contraignante** : La `limite_vitesse` d'une route est stockée
   mais n'est pas appliquée comme contrainte sur la vitesse réelle des véhicules.
   C'est un choix documenté (cf. README), conforme au cahier des charges qui indique
   que « la limite de vitesse appartient à la route ».

2. **Tests du code original** : Le fichier `tests/test_simulateur.py` existant utilise
   `unittest` et des imports relatifs depuis `models/` et `core/`. Il n'a pas été modifié
   (conservation du travail existant). Il n'est pas collecté par la configuration pytest
   actuelle (qui cible `tests/test_vehicule.py`, `test_route.py`, `test_simulation.py`).

3. **`main.py` non testé** : Le script principal (`main.py`) nécessite des dépendances
   optionnelles (`folium`, etc.) pour le module `out/carte.py`. Son exécution n'a pas
   été vérifiée dans ce rapport.

---

## Commandes exactes pour reproduire le résultat

```powershell
# Depuis le dossier simulateur_trafic/
cd "c:\TERMINAL\Tech de dev librairies\TP2\simulateur_trafic"

# Installation (une seule fois)
python -m pip install -e ".[dev]"

# Suite complète
python -m pytest tests/test_vehicule.py tests/test_route.py tests/test_simulation.py -v

# Par module
python -m pytest tests/test_vehicule.py -v
python -m pytest tests/test_route.py -v
python -m pytest tests/test_simulation.py -v
```
