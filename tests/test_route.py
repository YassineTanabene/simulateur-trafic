"""
Tests unitaires pour le module :mod:`simulateur.route`.

Couvre les cas :
- Création valide avec différentes combinaisons de paramètres.
- Rejet des noms invalides (non-str, vide).
- Rejet des longueurs invalides (<= 0 ou type incorrect).
- Rejet des limites de vitesse invalides (<= 0 ou type incorrect).
- Ajout d'un véhicule à la route.
- Absence de doublon lors de l'ajout du même objet véhicule.
- Mise à jour de plusieurs véhicules simultanément.
- Route vide (mettre_a_jour_vehicules ne plante pas).
- Durée nulle (positions inchangées).
- Véhicule atteignant exactement la fin de la route.
- Véhicule dépassant théoriquement la longueur → position bornée.
- Cohérence de la collection (ordre, count) après les opérations.
"""

import pytest
from simulateur.vehicule import Vehicule
from simulateur.route import Route


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def route_a1() -> Route:
    """Route 'A1' de 10 km avec limite de vitesse 90 km/h."""
    return Route("A1", longueur=10.0, limite_vitesse=90.0)


@pytest.fixture
def route_b1() -> Route:
    """Route 'B1' de 15 km avec limite de vitesse 70 km/h."""
    return Route("B1", longueur=15.0, limite_vitesse=70.0)


@pytest.fixture
def vehicule_lent() -> Vehicule:
    """Véhicule lent : 36 km/h, position initiale 0."""
    return Vehicule("V_lent", position=0.0, vitesse=36.0)


@pytest.fixture
def vehicule_rapide() -> Vehicule:
    """Véhicule rapide : 200 km/h, position initiale 0."""
    return Vehicule("V_rapide", position=0.0, vitesse=200.0)


# ---------------------------------------------------------------------------
# Création valide
# ---------------------------------------------------------------------------

class TestCreationValide:
    """Tests de création d'une Route avec des paramètres valides."""

    def test_attributs_apres_creation(self, route_a1):
        """Les attributs sont correctement initialisés après la création."""
        assert route_a1.nom == "A1"
        assert route_a1.longueur == pytest.approx(10.0)
        assert route_a1.limite_vitesse == pytest.approx(90.0)
        assert route_a1.vehicules == []

    def test_creation_longueur_entiere(self):
        """La longueur peut être fournie comme entier (converti en float)."""
        r = Route("R1", longueur=5, limite_vitesse=50)
        assert isinstance(r.longueur, float)
        assert r.longueur == pytest.approx(5.0)

    def test_creation_limite_vitesse_entiere(self):
        """La limite de vitesse peut être fournie comme entier (converti en float)."""
        r = Route("R1", longueur=5.0, limite_vitesse=50)
        assert isinstance(r.limite_vitesse, float)
        assert r.limite_vitesse == pytest.approx(50.0)

    def test_vehicules_liste_vide_initiale(self, route_a1):
        """La liste de véhicules est vide à la création."""
        assert len(route_a1.vehicules) == 0


# ---------------------------------------------------------------------------
# Validations : paramètres invalides
# ---------------------------------------------------------------------------

class TestValidationsCreation:
    """Tests de rejet des paramètres invalides lors de la création."""

    # --- Nom ---
    def test_nom_vide_leve_value_error(self):
        """Un nom vide lève ValueError."""
        with pytest.raises(ValueError, match="nom"):
            Route("", longueur=10.0, limite_vitesse=90.0)

    def test_nom_espaces_leve_value_error(self):
        """Un nom composé uniquement d'espaces lève ValueError."""
        with pytest.raises(ValueError, match="nom"):
            Route("   ", longueur=10.0, limite_vitesse=90.0)

    def test_nom_entier_leve_type_error(self):
        """Un nom entier lève TypeError."""
        with pytest.raises(TypeError, match="nom"):
            Route(42, longueur=10.0, limite_vitesse=90.0)

    # --- Longueur ---
    def test_longueur_zero_leve_value_error(self):
        """Une longueur nulle lève ValueError."""
        with pytest.raises(ValueError, match="longueur"):
            Route("R1", longueur=0, limite_vitesse=90.0)

    def test_longueur_negative_leve_value_error(self):
        """Une longueur négative lève ValueError."""
        with pytest.raises(ValueError, match="longueur"):
            Route("R1", longueur=-5.0, limite_vitesse=90.0)

    def test_longueur_string_leve_type_error(self):
        """Une longueur de type str lève TypeError."""
        with pytest.raises(TypeError, match="longueur"):
            Route("R1", longueur="dix", limite_vitesse=90.0)

    def test_longueur_none_leve_type_error(self):
        """Une longueur None lève TypeError."""
        with pytest.raises(TypeError, match="longueur"):
            Route("R1", longueur=None, limite_vitesse=90.0)

    # --- Limite de vitesse ---
    def test_limite_vitesse_zero_leve_value_error(self):
        """Une limite de vitesse nulle lève ValueError."""
        with pytest.raises(ValueError, match="vitesse"):
            Route("R1", longueur=10.0, limite_vitesse=0)

    def test_limite_vitesse_negative_leve_value_error(self):
        """Une limite de vitesse négative lève ValueError."""
        with pytest.raises(ValueError, match="vitesse"):
            Route("R1", longueur=10.0, limite_vitesse=-30.0)

    def test_limite_vitesse_string_leve_type_error(self):
        """Une limite de vitesse de type str lève TypeError."""
        with pytest.raises(TypeError, match="vitesse"):
            Route("R1", longueur=10.0, limite_vitesse="vite")


# ---------------------------------------------------------------------------
# Ajout de véhicules
# ---------------------------------------------------------------------------

class TestAjoutVehicule:
    """Tests de la méthode ajouter_vehicule."""

    def test_ajout_vehicule_simple(self, route_a1, vehicule_lent):
        """Un véhicule ajouté apparaît dans la liste."""
        route_a1.ajouter_vehicule(vehicule_lent)
        assert vehicule_lent in route_a1.vehicules

    def test_ajout_vehicule_met_a_jour_route_actuelle(self, route_a1, vehicule_lent):
        """Après ajout, route_actuelle du véhicule pointe vers la route."""
        route_a1.ajouter_vehicule(vehicule_lent)
        assert vehicule_lent.route_actuelle is route_a1

    def test_pas_de_doublon(self, route_a1, vehicule_lent):
        """Ajouter deux fois le même véhicule ne crée pas de doublon."""
        route_a1.ajouter_vehicule(vehicule_lent)
        route_a1.ajouter_vehicule(vehicule_lent)
        assert route_a1.vehicules.count(vehicule_lent) == 1
        assert len(route_a1.vehicules) == 1

    def test_ajout_plusieurs_vehicules(self, route_a1):
        """Plusieurs véhicules distincts peuvent être ajoutés."""
        v1 = Vehicule("V1", position=0.0, vitesse=50.0)
        v2 = Vehicule("V2", position=2.0, vitesse=70.0)
        route_a1.ajouter_vehicule(v1)
        route_a1.ajouter_vehicule(v2)
        assert len(route_a1.vehicules) == 2
        assert v1 in route_a1.vehicules
        assert v2 in route_a1.vehicules

    def test_ajout_vehicule_position_hors_route(self, route_a1):
        """Un véhicule avec une position > longueur est borné à la longueur."""
        v = Vehicule("V_far", position=50.0, vitesse=0.0)
        route_a1.ajouter_vehicule(v)
        assert v.position == pytest.approx(10.0)

    def test_ajout_non_vehicule_leve_type_error(self, route_a1):
        """Ajouter un objet qui n'est pas un Vehicule lève TypeError."""
        with pytest.raises(TypeError, match="Vehicule"):
            route_a1.ajouter_vehicule("pas un véhicule")


# ---------------------------------------------------------------------------
# Mise à jour des véhicules
# ---------------------------------------------------------------------------

class TestMettreAJourVehicules:
    """Tests de la méthode mettre_a_jour_vehicules."""

    def test_route_vide_sans_erreur(self, route_a1):
        """mettre_a_jour_vehicules sur une route vide ne lève aucune exception."""
        route_a1.mettre_a_jour_vehicules(60)  # ne doit pas planter

    def test_mise_a_jour_vehicule_unique(self, route_a1, vehicule_lent):
        """Un seul véhicule avance correctement après une mise à jour."""
        route_a1.ajouter_vehicule(vehicule_lent)
        route_a1.mettre_a_jour_vehicules(100)  # 36 * 100 / 3600 = 1.0 km
        assert vehicule_lent.position == pytest.approx(1.0)

    def test_mise_a_jour_plusieurs_vehicules(self, route_a1):
        """Plusieurs véhicules avancent chacun correctement."""
        v1 = Vehicule("V1", position=0.0, vitesse=36.0)
        v2 = Vehicule("V2", position=0.0, vitesse=72.0)
        route_a1.ajouter_vehicule(v1)
        route_a1.ajouter_vehicule(v2)
        route_a1.mettre_a_jour_vehicules(100)
        assert v1.position == pytest.approx(1.0)   # 36 * 100 / 3600
        assert v2.position == pytest.approx(2.0)   # 72 * 100 / 3600

    def test_duree_nulle_positions_inchangees(self, route_a1, vehicule_lent):
        """Une durée nulle ne modifie pas les positions."""
        route_a1.ajouter_vehicule(vehicule_lent)
        pos_avant = vehicule_lent.position
        route_a1.mettre_a_jour_vehicules(0)
        assert vehicule_lent.position == pytest.approx(pos_avant)

    def test_vehicule_depasse_longueur_borne(self, route_a1, vehicule_rapide):
        """Un véhicule qui dépasserait la longueur est borné à la longueur."""
        route_a1.ajouter_vehicule(vehicule_rapide)
        route_a1.mettre_a_jour_vehicules(3600)  # 200 km/h → 200 km → borné à 10 km
        assert vehicule_rapide.position == pytest.approx(10.0)

    def test_vehicule_atteint_exactement_fin(self, route_a1):
        """Un véhicule qui atteint exactement la fin reste à longueur."""
        v = Vehicule("V_exact", position=0.0, vitesse=36.0)
        route_a1.ajouter_vehicule(v)
        route_a1.mettre_a_jour_vehicules(1000)  # 36 * 1000 / 3600 = 10.0 km
        assert v.position == pytest.approx(10.0)

    def test_delta_t_negatif_leve_value_error(self, route_a1):
        """Un delta_t négatif dans mettre_a_jour_vehicules lève ValueError."""
        with pytest.raises(ValueError):
            route_a1.mettre_a_jour_vehicules(-1)

    def test_delta_t_string_leve_type_error(self, route_a1):
        """Un delta_t de type str dans mettre_a_jour_vehicules lève TypeError."""
        with pytest.raises(TypeError):
            route_a1.mettre_a_jour_vehicules("un")


# ---------------------------------------------------------------------------
# Cohérence de la collection
# ---------------------------------------------------------------------------

class TestCoherenceCollection:
    """Tests de cohérence de la liste vehicules après opérations."""

    def test_ordre_conservation(self, route_a1):
        """L'ordre d'ajout des véhicules est conservé."""
        v1 = Vehicule("V1")
        v2 = Vehicule("V2")
        v3 = Vehicule("V3")
        route_a1.ajouter_vehicule(v1)
        route_a1.ajouter_vehicule(v2)
        route_a1.ajouter_vehicule(v3)
        assert route_a1.vehicules == [v1, v2, v3]

    def test_count_apres_ajouts_et_tentative_doublon(self, route_a1):
        """Le nombre de véhicules reste cohérent après tentative de doublon."""
        v = Vehicule("VX")
        route_a1.ajouter_vehicule(v)
        route_a1.ajouter_vehicule(v)  # doublon ignoré
        assert len(route_a1.vehicules) == 1


# ---------------------------------------------------------------------------
# Représentations
# ---------------------------------------------------------------------------

class TestRepresentations:
    """Tests des méthodes __str__ et __repr__."""

    def test_str_contient_nom(self, route_a1):
        """__str__ contient le nom de la route."""
        assert "A1" in str(route_a1)

    def test_repr_contient_nom(self, route_a1):
        """__repr__ contient le nom de la route."""
        assert "A1" in repr(route_a1)



def test_creation_route(route_valide):
    assert route_valide.nom == "Route_Test"
    assert route_valide.longueur == 10
    assert route_valide.limite_vitesse == 90


def test_ajouter_vehicule(route_valide, vehicule_valide):
    route_valide.ajouter_vehicule(vehicule_valide)

    assert vehicule_valide in route_valide.vehicules
    assert vehicule_valide.route_actuelle == route_valide


#------------Tests paramétrés-------------------------------------------

@pytest.mark.parametrize(
    "nom, longueur, limite_vitesse, attendu",
    [
        ("R1", 10, 90, True),      # Cas normal
        ("R2", 50, 110, True),      # Cas normal
        ("R3", 0.1, 30, True),     # Cas limite
        ("R4", 0, 90, False),       # Longueur invalide
        ("R5", 10, 0, False),       # Vitesse invalide
    ]
)
def test_creation_route_parametree(
    nom, longueur, limite_vitesse, attendu
):
    if attendu:
        route = Route(nom, longueur, limite_vitesse)
        assert route.longueur == longueur
        assert route.limite_vitesse == limite_vitesse
    else:
        with pytest.raises(ValueError):
            Route(nom, longueur, limite_vitesse)

#------------------------------Tests d'exceptions-------------------------------------------

def test_route_longueur_invalide():
    with pytest.raises(ValueError):
        Route("R1", -5, 90)


def test_route_vitesse_invalide():
    with pytest.raises(ValueError):
        Route("R1", 10, -20)

