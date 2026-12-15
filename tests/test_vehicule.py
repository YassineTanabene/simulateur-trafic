"""
Tests unitaires pour le module :mod:`simulateur.vehicule`.

Couvre les cas :
- Création valide avec différentes combinaisons de paramètres.
- Position initiale nulle.
- Vitesse nulle.
- Déplacement normal avec vérification des unités.
- Durée nulle (aucun déplacement).
- Vitesse nulle (position inchangée).
- Cohérence entre vitesse, durée et distance parcourue.
- Rejet des identifiants invalides (non-str, vide).
- Rejet des positions négatives ou de type invalide.
- Rejet des vitesses négatives ou de type invalide.
- Rejet des durées négatives ou de type invalide dans avancer().
- Comportement de bornage lorsque le véhicule est sur une route.
"""

import pytest
from simulateur.vehicule import Vehicule
from simulateur.route import Route


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def vehicule_standard() -> Vehicule:
    """Véhicule de référence : identifiant 'V1', position 0, vitesse 90 km/h."""
    return Vehicule("V1", position=0.0, vitesse=90.0)


@pytest.fixture
def vehicule_arret() -> Vehicule:
    """Véhicule à l'arrêt (vitesse nulle)."""
    return Vehicule("V_stop", position=5.0, vitesse=0.0)


@pytest.fixture
def route_10km() -> Route:
    """Route de 10 km avec limite de vitesse 90 km/h."""
    return Route("A1", longueur=10.0, limite_vitesse=90.0)


# ---------------------------------------------------------------------------
# Création valide
# ---------------------------------------------------------------------------

class TestCreationValide:
    """Tests de création d'un Vehicule avec des paramètres valides."""

    def test_creation_parametres_complets(self):
        """Un véhicule créé avec des paramètres valides possède les bons attributs."""
        v = Vehicule("V42", position=3.0, vitesse=60.0)
        assert v.identifiant == "V42"
        assert v.position == pytest.approx(3.0)
        assert v.vitesse == pytest.approx(60.0)
        assert v.route_actuelle is None

    def test_creation_valeurs_defaut(self):
        """Un véhicule créé avec uniquement l'identifiant a position=0 et vitesse=0."""
        v = Vehicule("V0")
        assert v.position == pytest.approx(0.0)
        assert v.vitesse == pytest.approx(0.0)

    def test_creation_position_zero(self):
        """Position initiale nulle est acceptée."""
        v = Vehicule("V1", position=0.0, vitesse=50.0)
        assert v.position == pytest.approx(0.0)

    def test_creation_vitesse_zero(self):
        """Vitesse initiale nulle est acceptée."""
        v = Vehicule("V1", position=2.0, vitesse=0.0)
        assert v.vitesse == pytest.approx(0.0)

    def test_creation_position_entier(self):
        """La position peut être fournie comme un entier (converti en float)."""
        v = Vehicule("V1", position=5, vitesse=30.0)
        assert isinstance(v.position, float)
        assert v.position == pytest.approx(5.0)

    def test_creation_vitesse_entier(self):
        """La vitesse peut être fournie comme un entier (converti en float)."""
        v = Vehicule("V1", position=0.0, vitesse=90)
        assert isinstance(v.vitesse, float)
        assert v.vitesse == pytest.approx(90.0)

    def test_route_actuelle_none_par_defaut(self):
        """La route actuelle est None par défaut."""
        v = Vehicule("V1")
        assert v.route_actuelle is None


# ---------------------------------------------------------------------------
# Déplacement normal
# ---------------------------------------------------------------------------

class TestAvancerNormal:
    """Tests du déplacement normal du véhicule."""

    def test_deplacement_une_heure(self, vehicule_standard):
        """À 90 km/h pendant 3600 s, le véhicule parcourt exactement 90 km."""
        vehicule_standard.avancer(3600)
        assert vehicule_standard.position == pytest.approx(90.0)

    def test_deplacement_demi_heure(self):
        """À 60 km/h pendant 1800 s, le véhicule parcourt 30 km."""
        v = Vehicule("V1", position=0.0, vitesse=60.0)
        v.avancer(1800)
        assert v.position == pytest.approx(30.0)

    def test_deplacement_60_secondes(self):
        """À 60 km/h pendant 60 s, le véhicule parcourt exactement 1 km."""
        v = Vehicule("V1", position=0.0, vitesse=60.0)
        v.avancer(60)
        assert v.position == pytest.approx(1.0)

    def test_deplacement_accumule(self):
        """Deux déplacements successifs s'accumulent correctement."""
        v = Vehicule("V1", position=0.0, vitesse=36.0)
        v.avancer(100)   # 36 * 100 / 3600 = 1.0 km
        v.avancer(100)   # +1.0 km
        assert v.position == pytest.approx(2.0)

    def test_formule_unites(self):
        """Vérifie la formule distance = vitesse * delta_t / 3600."""
        vitesse = 120.0
        delta_t = 500
        v = Vehicule("V1", position=0.0, vitesse=vitesse)
        v.avancer(delta_t)
        attendu = vitesse * delta_t / 3600
        assert v.position == pytest.approx(attendu)

    def test_position_initiale_non_nulle(self):
        """Le déplacement s'ajoute correctement à une position initiale non nulle."""
        v = Vehicule("V1", position=5.0, vitesse=36.0)
        v.avancer(100)  # 36 * 100 / 3600 = 1.0 km
        assert v.position == pytest.approx(6.0)


# ---------------------------------------------------------------------------
# Durée et vitesse nulles
# ---------------------------------------------------------------------------

class TestCasLimites:
    """Tests des cas limites de déplacement."""

    def test_duree_nulle_position_inchangee(self, vehicule_standard):
        """Une durée nulle ne modifie pas la position."""
        pos_initiale = vehicule_standard.position
        vehicule_standard.avancer(0)
        assert vehicule_standard.position == pytest.approx(pos_initiale)

    def test_vitesse_nulle_position_inchangee(self, vehicule_arret):
        """Un véhicule à l'arrêt ne change pas de position, quelle que soit la durée."""
        pos_initiale = vehicule_arret.position
        vehicule_arret.avancer(3600)
        assert vehicule_arret.position == pytest.approx(pos_initiale)

    def test_duree_nulle_et_vitesse_nulle(self):
        """Durée nulle + vitesse nulle → position inchangée."""
        v = Vehicule("V1", position=3.0, vitesse=0.0)
        v.avancer(0)
        assert v.position == pytest.approx(3.0)

    def test_bornage_fin_de_route(self, route_10km):
        """Un véhicule sur une route de 10 km ne dépasse pas 10 km."""
        v = Vehicule("V_fast", position=0.0, vitesse=200.0)
        route_10km.ajouter_vehicule(v)
        v.avancer(3600)  # 200 km/h × 1 h = 200 km → borné à 10 km
        assert v.position == pytest.approx(10.0)

    def test_position_exactement_fin_de_route(self, route_10km):
        """Un véhicule atteignant exactement la fin de la route reste à longueur."""
        v = Vehicule("V_exact", position=0.0, vitesse=36.0)
        route_10km.ajouter_vehicule(v)
        v.avancer(1000)  # 36 * 1000 / 3600 = 10.0 km
        assert v.position == pytest.approx(10.0)

    def test_sans_route_pas_de_bornage(self):
        """Sans route, la position peut dépasser n'importe quelle valeur."""
        v = Vehicule("V_libre", position=0.0, vitesse=200.0)
        v.avancer(3600)  # 200 km
        assert v.position == pytest.approx(200.0)


# ---------------------------------------------------------------------------
# Validations : identifiant invalide
# ---------------------------------------------------------------------------

class TestValidationIdentifiant:
    """Tests de rejet des identifiants invalides."""

    def test_identifiant_vide_leve_value_error(self):
        """Un identifiant vide lève ValueError."""
        with pytest.raises(ValueError, match="identifiant"):
            Vehicule("")

    def test_identifiant_espaces_leve_value_error(self):
        """Un identifiant composé uniquement d'espaces lève ValueError."""
        with pytest.raises(ValueError, match="identifiant"):
            Vehicule("   ")

    def test_identifiant_entier_leve_type_error(self):
        """Un identifiant entier lève TypeError."""
        with pytest.raises(TypeError, match="identifiant"):
            Vehicule(42)

    def test_identifiant_none_leve_type_error(self):
        """Un identifiant None lève TypeError."""
        with pytest.raises(TypeError, match="identifiant"):
            Vehicule(None)


# ---------------------------------------------------------------------------
# Validations : position invalide
# ---------------------------------------------------------------------------

class TestValidationPosition:
    """Tests de rejet des positions invalides."""

    def test_position_negative_leve_value_error(self):
        """Une position négative lève ValueError."""
        with pytest.raises(ValueError, match="position"):
            Vehicule("V1", position=-1.0)

    def test_position_string_leve_type_error(self):
        """Une position de type str lève TypeError."""
        with pytest.raises(TypeError, match="position"):
            Vehicule("V1", position="loin")

    def test_position_none_leve_type_error(self):
        """Une position None lève TypeError."""
        with pytest.raises(TypeError, match="position"):
            Vehicule("V1", position=None)


# ---------------------------------------------------------------------------
# Validations : vitesse invalide
# ---------------------------------------------------------------------------

class TestValidationVitesse:
    """Tests de rejet des vitesses invalides."""

    def test_vitesse_negative_leve_value_error(self):
        """Une vitesse négative lève ValueError."""
        with pytest.raises(ValueError, match="vitesse"):
            Vehicule("V1", vitesse=-10.0)

    def test_vitesse_string_leve_type_error(self):
        """Une vitesse de type str lève TypeError."""
        with pytest.raises(TypeError, match="vitesse"):
            Vehicule("V1", vitesse="vite")

    def test_vitesse_none_leve_type_error(self):
        """Une vitesse None lève TypeError."""
        with pytest.raises(TypeError, match="vitesse"):
            Vehicule("V1", vitesse=None)


# ---------------------------------------------------------------------------
# Validations : delta_t invalide dans avancer()
# ---------------------------------------------------------------------------

class TestValidationAvancer:
    """Tests de rejet des durées invalides dans avancer()."""

    def test_delta_t_negatif_leve_value_error(self, vehicule_standard):
        """Un delta_t négatif dans avancer() lève ValueError."""
        with pytest.raises(ValueError, match="durée"):
            vehicule_standard.avancer(-1)

    def test_delta_t_string_leve_type_error(self, vehicule_standard):
        """Un delta_t de type str dans avancer() lève TypeError."""
        with pytest.raises(TypeError, match="durée"):
            vehicule_standard.avancer("vite")

    def test_delta_t_none_leve_type_error(self, vehicule_standard):
        """Un delta_t None dans avancer() lève TypeError."""
        with pytest.raises(TypeError, match="durée"):
            vehicule_standard.avancer(None)


# ---------------------------------------------------------------------------
# Représentations
# ---------------------------------------------------------------------------

class TestRepresentations:
    """Tests des méthodes __str__ et __repr__."""

    def test_str_contient_identifiant(self, vehicule_standard):
        """__str__ contient l'identifiant du véhicule."""
        assert "V1" in str(vehicule_standard)

    def test_repr_contient_identifiant(self, vehicule_standard):
        """__repr__ contient l'identifiant du véhicule."""
        assert "V1" in repr(vehicule_standard)


#------------------------------------tests d'exceptions----------------------------------------
def test_avancer_delta_t_negatif(vehicule_valide):
    with pytest.raises(ValueError):
        vehicule_valide.avancer(-10)