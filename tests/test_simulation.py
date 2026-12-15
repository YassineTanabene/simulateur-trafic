"""
Tests unitaires pour le module :mod:`simulateur.simulation`.

Couvre les cas :
- Création valide avec liste de routes non vide et vide.
- Nombre de tours valide (> 0).
- Zéro tour accepté (historique vide retourné).
- Nombre de tours négatif → ValueError.
- Pas de temps négatif → ValueError.
- Type invalide pour n_tours → TypeError.
- Type invalide pour delta_t → TypeError.
- Évolution correcte sur plusieurs tours.
- Vitesse nulle (positions inchangées).
- Route vide (pas de plantage, historique sans véhicule).
- Respect de la longueur des routes (bornage).
- Historique cohérent : taille, structure, numérotation des tours.
- Réseau / collection de routes vide.
- Réinitialisation de l'historique à chaque appel à lancer().
"""

import pytest
from simulateur.vehicule import Vehicule
from simulateur.route import Route
from simulateur.simulation import Simulation


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def route_a1() -> Route:
    """Route 'A1' de 10 km, limite 90 km/h."""
    return Route("A1", longueur=10.0, limite_vitesse=90.0)


@pytest.fixture
def route_b1() -> Route:
    """Route 'B1' de 20 km, limite 130 km/h."""
    return Route("B1", longueur=20.0, limite_vitesse=130.0)


@pytest.fixture
def vehicule_v1() -> Vehicule:
    """Véhicule 'V1' à 36 km/h, position initiale 0."""
    return Vehicule("V1", position=0.0, vitesse=36.0)


@pytest.fixture
def vehicule_v2() -> Vehicule:
    """Véhicule 'V2' à 72 km/h, position initiale 0."""
    return Vehicule("V2", position=0.0, vitesse=72.0)


@pytest.fixture
def sim_route_avec_vehicule(route_a1, vehicule_v1) -> Simulation:
    """Simulation avec une route de 10 km et un véhicule à 36 km/h."""
    route_a1.ajouter_vehicule(vehicule_v1)
    return Simulation([route_a1])


@pytest.fixture
def sim_vide() -> Simulation:
    """Simulation sans aucune route."""
    return Simulation([])


# ---------------------------------------------------------------------------
# Création valide
# ---------------------------------------------------------------------------

class TestCreationValide:
    """Tests de création d'une Simulation valide."""

    def test_creation_avec_routes(self, route_a1):
        """Une simulation est créée avec une liste de routes non vide."""
        sim = Simulation([route_a1])
        assert len(sim.routes) == 1
        assert sim.historique == []

    def test_creation_routes_vides(self):
        """Une simulation peut être créée avec une liste de routes vide."""
        sim = Simulation([])
        assert sim.routes == []
        assert sim.historique == []

    def test_creation_type_invalide_leve_type_error(self):
        """Passer autre chose qu'une liste lève TypeError."""
        with pytest.raises(TypeError, match="liste"):
            Simulation("pas une liste")

    def test_creation_element_invalide_leve_type_error(self, vehicule_v1):
        """Un élément non-Route dans la liste lève TypeError."""
        with pytest.raises(TypeError, match="Route"):
            Simulation([vehicule_v1])


# ---------------------------------------------------------------------------
# Nombre de tours valide
# ---------------------------------------------------------------------------

class TestNombreTours:
    """Tests du paramètre n_tours."""

    def test_zero_tours_historique_vide(self, sim_route_avec_vehicule):
        """Zéro tour retourne un historique vide."""
        historique = sim_route_avec_vehicule.lancer(n_tours=0, delta_t=60)
        assert historique == []

    def test_zero_tours_positions_inchangees(self, route_a1, vehicule_v1):
        """Zéro tour ne modifie pas les positions des véhicules."""
        route_a1.ajouter_vehicule(vehicule_v1)
        sim = Simulation([route_a1])
        sim.lancer(n_tours=0, delta_t=60)
        assert vehicule_v1.position == pytest.approx(0.0)

    def test_un_tour(self, sim_route_avec_vehicule, vehicule_v1):
        """Un tour donne un historique avec une entrée."""
        historique = sim_route_avec_vehicule.lancer(n_tours=1, delta_t=100)
        assert len(historique) == 1

    def test_trois_tours(self, sim_route_avec_vehicule):
        """Trois tours donnent un historique avec trois entrées."""
        historique = sim_route_avec_vehicule.lancer(n_tours=3, delta_t=100)
        assert len(historique) == 3

    def test_n_tours_negatif_leve_value_error(self, sim_route_avec_vehicule):
        """Un nombre de tours négatif lève ValueError."""
        with pytest.raises(ValueError, match="n_tours"):
            sim_route_avec_vehicule.lancer(n_tours=-1, delta_t=60)

    def test_n_tours_float_leve_type_error(self, sim_route_avec_vehicule):
        """Un n_tours flottant lève TypeError."""
        with pytest.raises(TypeError, match="n_tours"):
            sim_route_avec_vehicule.lancer(n_tours=2.5, delta_t=60)

    def test_n_tours_string_leve_type_error(self, sim_route_avec_vehicule):
        """Un n_tours de type str lève TypeError."""
        with pytest.raises(TypeError, match="n_tours"):
            sim_route_avec_vehicule.lancer(n_tours="trois", delta_t=60)

    def test_n_tours_none_leve_type_error(self, sim_route_avec_vehicule):
        """Un n_tours None lève TypeError."""
        with pytest.raises(TypeError, match="n_tours"):
            sim_route_avec_vehicule.lancer(n_tours=None, delta_t=60)


# ---------------------------------------------------------------------------
# Pas de temps (delta_t)
# ---------------------------------------------------------------------------

class TestDeltaT:
    """Tests du paramètre delta_t."""

    def test_delta_t_nul_positions_inchangees(self, route_a1, vehicule_v1):
        """Un pas de temps nul ne modifie pas les positions."""
        route_a1.ajouter_vehicule(vehicule_v1)
        sim = Simulation([route_a1])
        sim.lancer(n_tours=5, delta_t=0)
        assert vehicule_v1.position == pytest.approx(0.0)

    def test_delta_t_negatif_leve_value_error(self, sim_route_avec_vehicule):
        """Un pas de temps négatif lève ValueError."""
        with pytest.raises(ValueError, match="delta_t"):
            sim_route_avec_vehicule.lancer(n_tours=1, delta_t=-10)

    def test_delta_t_string_leve_type_error(self, sim_route_avec_vehicule):
        """Un pas de temps de type str lève TypeError."""
        with pytest.raises(TypeError, match="delta_t"):
            sim_route_avec_vehicule.lancer(n_tours=1, delta_t="long")

    def test_delta_t_none_leve_type_error(self, sim_route_avec_vehicule):
        """Un pas de temps None lève TypeError."""
        with pytest.raises(TypeError, match="delta_t"):
            sim_route_avec_vehicule.lancer(n_tours=1, delta_t=None)


# ---------------------------------------------------------------------------
# Évolution correcte des positions
# ---------------------------------------------------------------------------

class TestEvolutionPositions:
    """Tests de l'évolution correcte des positions sur plusieurs tours."""

    def test_evolution_sur_un_tour(self, route_a1, vehicule_v1):
        """Après 1 tour de 100 s à 36 km/h : position = 1.0 km."""
        route_a1.ajouter_vehicule(vehicule_v1)
        sim = Simulation([route_a1])
        sim.lancer(n_tours=1, delta_t=100)
        # 36 * 100 / 3600 = 1.0 km
        assert vehicule_v1.position == pytest.approx(1.0)

    def test_evolution_sur_trois_tours(self, route_a1, vehicule_v1):
        """Après 3 tours de 100 s à 36 km/h : position = 3.0 km."""
        route_a1.ajouter_vehicule(vehicule_v1)
        sim = Simulation([route_a1])
        sim.lancer(n_tours=3, delta_t=100)
        assert vehicule_v1.position == pytest.approx(3.0)

    def test_vitesse_nulle_position_inchangee(self, route_a1):
        """Un véhicule à vitesse nulle ne change pas de position."""
        v = Vehicule("V_stop", position=5.0, vitesse=0.0)
        route_a1.ajouter_vehicule(v)
        sim = Simulation([route_a1])
        sim.lancer(n_tours=5, delta_t=100)
        assert v.position == pytest.approx(5.0)

    def test_deux_vehicules_evolution_independante(self, route_a1, vehicule_v1, vehicule_v2):
        """Deux véhicules à des vitesses différentes évoluent indépendamment."""
        route_a1.ajouter_vehicule(vehicule_v1)  # 36 km/h
        route_a1.ajouter_vehicule(vehicule_v2)  # 72 km/h
        sim = Simulation([route_a1])
        sim.lancer(n_tours=1, delta_t=100)
        # V1 : 36 * 100 / 3600 = 1.0 km
        # V2 : 72 * 100 / 3600 = 2.0 km
        assert vehicule_v1.position == pytest.approx(1.0)
        assert vehicule_v2.position == pytest.approx(2.0)

    def test_deux_routes_evolution(self, route_a1, route_b1):
        """Les véhicules sur deux routes différentes évoluent correctement."""
        v1 = Vehicule("V1", position=0.0, vitesse=36.0)
        v2 = Vehicule("V2", position=0.0, vitesse=72.0)
        route_a1.ajouter_vehicule(v1)
        route_b1.ajouter_vehicule(v2)
        sim = Simulation([route_a1, route_b1])
        sim.lancer(n_tours=1, delta_t=100)
        assert v1.position == pytest.approx(1.0)
        assert v2.position == pytest.approx(2.0)

    def test_bornage_respecte(self, route_a1):
        """Un véhicule rapide est borné à la longueur de la route."""
        v = Vehicule("V_rapide", position=0.0, vitesse=200.0)
        route_a1.ajouter_vehicule(v)
        sim = Simulation([route_a1])
        sim.lancer(n_tours=1, delta_t=3600)  # 200 km → borné à 10 km
        assert v.position == pytest.approx(10.0)

    def test_bornage_reste_apres_plusieurs_tours(self, route_a1):
        """Un véhicule borné reste en fin de route lors des tours suivants."""
        v = Vehicule("V_rapide", position=0.0, vitesse=200.0)
        route_a1.ajouter_vehicule(v)
        sim = Simulation([route_a1])
        sim.lancer(n_tours=5, delta_t=3600)
        assert v.position == pytest.approx(10.0)


# ---------------------------------------------------------------------------
# Route vide
# ---------------------------------------------------------------------------

class TestRouteVide:
    """Tests avec une route sans véhicule."""

    def test_route_vide_sans_erreur(self, route_a1):
        """Une simulation sur une route vide ne lève pas d'exception."""
        sim = Simulation([route_a1])
        historique = sim.lancer(n_tours=3, delta_t=60)
        assert len(historique) == 3

    def test_route_vide_historique_vehicules_vides(self, route_a1):
        """L'historique d'une route vide ne contient aucun véhicule."""
        sim = Simulation([route_a1])
        historique = sim.lancer(n_tours=2, delta_t=60)
        for entree in historique:
            assert entree["vehicules"] == []

    def test_reseau_vide_sans_erreur(self, sim_vide):
        """Une simulation sans routes ne lève pas d'exception."""
        historique = sim_vide.lancer(n_tours=3, delta_t=60)
        assert len(historique) == 3


# ---------------------------------------------------------------------------
# Cohérence de l'historique
# ---------------------------------------------------------------------------

class TestHistorique:
    """Tests de cohérence de l'historique retourné par lancer()."""

    def test_historique_taille_egale_n_tours(self, sim_route_avec_vehicule):
        """L'historique a autant d'entrées que de tours."""
        n = 4
        historique = sim_route_avec_vehicule.lancer(n_tours=n, delta_t=100)
        assert len(historique) == n

    def test_historique_numerotation_tours(self, sim_route_avec_vehicule):
        """Les tours sont numérotés de 1 à n_tours."""
        historique = sim_route_avec_vehicule.lancer(n_tours=3, delta_t=100)
        numeros = [e["tour"] for e in historique]
        assert numeros == [1, 2, 3]

    def test_historique_structure_entree(self, route_a1, vehicule_v1):
        """Chaque entrée de l'historique a les clés 'tour' et 'vehicules'."""
        route_a1.ajouter_vehicule(vehicule_v1)
        sim = Simulation([route_a1])
        historique = sim.lancer(n_tours=1, delta_t=100)
        entree = historique[0]
        assert "tour" in entree
        assert "vehicules" in entree

    def test_historique_structure_vehicule(self, route_a1, vehicule_v1):
        """Chaque état de véhicule a les clés requises."""
        route_a1.ajouter_vehicule(vehicule_v1)
        sim = Simulation([route_a1])
        historique = sim.lancer(n_tours=1, delta_t=100)
        etat_v = historique[0]["vehicules"][0]
        assert "identifiant" in etat_v
        assert "position" in etat_v
        assert "vitesse" in etat_v
        assert "route" in etat_v

    def test_historique_positions_croissantes(self, route_a1):
        """Les positions enregistrées dans l'historique croissent tour après tour."""
        v = Vehicule("V1", position=0.0, vitesse=36.0)
        route_a1.ajouter_vehicule(v)
        sim = Simulation([route_a1])
        historique = sim.lancer(n_tours=3, delta_t=100)
        positions = [h["vehicules"][0]["position"] for h in historique]
        assert positions == sorted(positions)

    def test_historique_reinitialise_entre_appels(self, sim_route_avec_vehicule):
        """L'historique est réinitialisé à chaque appel à lancer()."""
        sim_route_avec_vehicule.lancer(n_tours=3, delta_t=100)
        # Note: les positions ont changé, mais on vérifie la réinitialisation
        # en relançant avec 0 tour
        historique = sim_route_avec_vehicule.lancer(n_tours=0, delta_t=60)
        assert historique == []
        assert sim_route_avec_vehicule.historique == []

    def test_historique_identifiant_correct(self, route_a1, vehicule_v1):
        """L'identifiant du véhicule dans l'historique correspond à l'objet."""
        route_a1.ajouter_vehicule(vehicule_v1)
        sim = Simulation([route_a1])
        historique = sim.lancer(n_tours=1, delta_t=100)
        assert historique[0]["vehicules"][0]["identifiant"] == "V1"

    def test_historique_nom_route_correct(self, route_a1, vehicule_v1):
        """Le nom de route dans l'historique correspond à la route."""
        route_a1.ajouter_vehicule(vehicule_v1)
        sim = Simulation([route_a1])
        historique = sim.lancer(n_tours=1, delta_t=100)
        assert historique[0]["vehicules"][0]["route"] == "A1"
