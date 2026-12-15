"""
Tests unitaires et d'intégration pour le module :mod:`simulateur.traffic_lights`
et son intégration dans :class:`~simulateur.route.Route`,
:class:`~simulateur.vehicule.Vehicule` et :class:`~simulateur.simulation.Simulation`.
"""

import pytest

from simulateur import Route, Simulation, TrafficLight, Vehicule


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def feu_standard() -> TrafficLight:
    """Feu de référence : RED=10 s, GREEN=20 s, ORANGE=5 s, état initial RED."""
    return TrafficLight(
        light_id="F1",
        state="RED",
        red_duration=10.0,
        green_duration=20.0,
        orange_duration=5.0,
    )


@pytest.fixture
def route_avec_feu(feu_standard: TrafficLight) -> Route:
    """Route de 10 km équipée d'un feu de circulation."""
    return Route("A1", longueur=10.0, limite_vitesse=90.0, traffic_light=feu_standard)


# ---------------------------------------------------------------------------
# 1. Création valide et représentations
# ---------------------------------------------------------------------------


class TestCreationTrafficLight:
    """Tests d'initialisation d'un feu avec des paramètres valides."""

    def test_creation_parametres_explicites(self, feu_standard: TrafficLight):
        """Les attributs sont correctement initialisés."""
        assert feu_standard.light_id == "F1"
        assert feu_standard.state == "RED"
        assert feu_standard.get_state() == "RED"
        assert feu_standard.red_duration == pytest.approx(10.0)
        assert feu_standard.green_duration == pytest.approx(20.0)
        assert feu_standard.orange_duration == pytest.approx(5.0)
        assert feu_standard.timer == pytest.approx(0.0)

    def test_creation_valeurs_par_defaut(self):
        """Un feu créé avec le seul identifiant utilise les valeurs par défaut."""
        feu = TrafficLight("F_def")
        assert feu.state == "RED"
        assert feu.red_duration == pytest.approx(30.0)
        assert feu.green_duration == pytest.approx(30.0)
        assert feu.orange_duration == pytest.approx(5.0)
        assert feu.timer == pytest.approx(0.0)

    @pytest.mark.parametrize("etat_initial", ["RED", "GREEN", "ORANGE"])
    def test_creation_tous_etats_autorises(self, etat_initial: str):
        """Chacun des trois états autorisés est accepté à la création."""
        feu = TrafficLight("F_init", state=etat_initial)
        assert feu.get_state() == etat_initial

    def test_representations_str_et_repr(self, feu_standard: TrafficLight):
        """__str__ et __repr__ contiennent l'identifiant et l'état du feu."""
        assert "F1" in str(feu_standard)
        assert "RED" in str(feu_standard)
        assert "TrafficLight" in repr(feu_standard)


# ---------------------------------------------------------------------------
# 2, 3, 9, 10. Validations et exceptions
# ---------------------------------------------------------------------------


class TestValidationsTrafficLight:
    """Tests de rejet des paramètres invalides."""

    @pytest.mark.parametrize(
        "champ, valeur",
        [
            ("red_duration", -1),
            ("red_duration", -0.5),
            ("green_duration", -10),
            ("orange_duration", -3.0),
        ],
    )
    def test_durees_negatives_levent_value_error(self, champ: str, valeur: float):
        """Toute durée négative lève ValueError."""
        kwargs = {champ: valeur}
        with pytest.raises(ValueError, match="strictement positif"):
            TrafficLight("F_neg", **kwargs)

    @pytest.mark.parametrize(
        "champ",
        ["red_duration", "green_duration", "orange_duration"],
    )
    def test_durees_nulles_levent_value_error(self, champ: str):
        """Toute durée nulle lève ValueError."""
        with pytest.raises(ValueError, match="strictement positif"):
            TrafficLight("F_zero", **{champ: 0})

    @pytest.mark.parametrize("etat_invalide", ["BLUE", "YELLOW", "red", "", "   "])
    def test_etats_invalides_levent_value_error(self, etat_invalide: str):
        """Un état en dehors de {RED, GREEN, ORANGE} lève ValueError."""
        with pytest.raises(ValueError, match="État invalide"):
            TrafficLight("F_bad_state", state=etat_invalide)

    def test_affectation_etat_invalide_leve_value_error(self, feu_standard: TrafficLight):
        """La modification directe de state vers un état invalide lève ValueError."""
        with pytest.raises(ValueError, match="État invalide"):
            feu_standard.state = "PURPLE"

    @pytest.mark.parametrize("etat_non_str", [123, None, ["RED"]])
    def test_etat_type_invalide_leve_type_error(self, etat_non_str):
        """Un état qui n'est pas une chaîne lève TypeError."""
        with pytest.raises(TypeError, match="chaîne"):
            TrafficLight("F_type_state", state=etat_non_str)

    @pytest.mark.parametrize("elapsed_invalide", [-1, -0.01, -100])
    def test_elapsed_time_negatif_leve_value_error(
        self, feu_standard: TrafficLight, elapsed_invalide: float
    ):
        """Un elapsed_time négatif dans update() lève ValueError."""
        with pytest.raises(ValueError, match="positif ou nul"):
            feu_standard.update(elapsed_invalide)

    @pytest.mark.parametrize("elapsed_type_invalide", ["10", None, True])
    def test_elapsed_time_type_invalide_leve_type_error(
        self, feu_standard: TrafficLight, elapsed_type_invalide
    ):
        """Un elapsed_time non numérique ou booléen lève TypeError."""
        with pytest.raises(TypeError, match="nombre"):
            feu_standard.update(elapsed_type_invalide)

    @pytest.mark.parametrize("bad_id", ["", "   "])
    def test_identifiant_vide_leve_value_error(self, bad_id: str):
        """Un light_id vide lève ValueError."""
        with pytest.raises(ValueError, match="identifiant"):
            TrafficLight(bad_id)

    def test_identifiant_non_str_leve_type_error(self):
        """Un light_id non chaîne lève TypeError."""
        with pytest.raises(TypeError, match="identifiant"):
            TrafficLight(42)  # type: ignore[arg-type]

    def test_timer_negatif_interdit(self, feu_standard: TrafficLight):
        """Le timer ne peut jamais être négatif."""
        with pytest.raises(ValueError, match="positif ou nul"):
            TrafficLight("F_t", timer=-1.0)
        with pytest.raises(ValueError, match="positif ou nul"):
            feu_standard.timer = -0.5


# ---------------------------------------------------------------------------
# 4, 5, 6, 7, 8. Transitions, timer, can_pass() et reset()
# ---------------------------------------------------------------------------


class TestCycleEtComportementTrafficLight:
    """Tests du cycle RED → GREEN → ORANGE → RED et des transitions."""

    def test_changement_manuel_etat_et_remise_a_zero_timer(
        self, feu_standard: TrafficLight
    ):
        """change_state() suit RED → GREEN → ORANGE → RED et remet timer à 0."""
        feu_standard.update(4.0)
        assert feu_standard.timer == pytest.approx(4.0)

        feu_standard.change_state()
        assert feu_standard.get_state() == "GREEN"
        assert feu_standard.timer == pytest.approx(0.0)

        feu_standard.update(7.0)
        feu_standard.change_state()
        assert feu_standard.get_state() == "ORANGE"
        assert feu_standard.timer == pytest.approx(0.0)

        feu_standard.change_state()
        assert feu_standard.get_state() == "RED"
        assert feu_standard.timer == pytest.approx(0.0)

    def test_update_sans_expiration(self, feu_standard: TrafficLight):
        """Avant expiration de la durée, l'état reste identique et timer augmente."""
        feu_standard.update(6.5)
        assert feu_standard.get_state() == "RED"
        assert feu_standard.timer == pytest.approx(6.5)

    def test_transition_automatique_apres_expiration_exacte(
        self, feu_standard: TrafficLight
    ):
        """Atteindre exactement la durée de l'état déclenche la transition."""
        feu_standard.update(10.0)
        assert feu_standard.get_state() == "GREEN"
        assert feu_standard.timer == pytest.approx(0.0)

        feu_standard.update(20.0)
        assert feu_standard.get_state() == "ORANGE"
        assert feu_standard.timer == pytest.approx(0.0)

        feu_standard.update(5.0)
        assert feu_standard.get_state() == "RED"
        assert feu_standard.timer == pytest.approx(0.0)

    @pytest.mark.parametrize(
        "elapsed, etat_attendu, timer_attendu",
        [
            (12.0, "GREEN", 2.0),   # 10 (RED) + 2 dans GREEN
            (32.0, "ORANGE", 2.0),  # 10 (RED) + 20 (GREEN) + 2 dans ORANGE
            (35.0, "RED", 0.0),     # 1 cycle complet exact (10 + 20 + 5)
            (83.0, "GREEN", 3.0),   # 2 cycles complets (70) + 10 (RED) + 3 dans GREEN
        ],
    )
    def test_grandes_valeurs_elapsed_time_et_transitions_multiples(
        self,
        feu_standard: TrafficLight,
        elapsed: float,
        etat_attendu: str,
        timer_attendu: float,
    ):
        """Un grand elapsed_time effectue plusieurs transitions avec reste exact."""
        feu_standard.update(elapsed)
        assert feu_standard.get_state() == etat_attendu
        assert feu_standard.timer == pytest.approx(timer_attendu)

    def test_update_temps_nul(self, feu_standard: TrafficLight):
        """update(0) ne modifie ni l'état ni le timer."""
        feu_standard.update(3.0)
        feu_standard.update(0.0)
        assert feu_standard.get_state() == "RED"
        assert feu_standard.timer == pytest.approx(3.0)

    @pytest.mark.parametrize(
        "etat, passage_autorise",
        [
            ("RED", False),
            ("GREEN", True),
            ("ORANGE", False),
        ],
    )
    def test_can_pass_selon_etat(self, etat: str, passage_autorise: bool):
        """can_pass() retourne True uniquement lorsque le feu est GREEN."""
        feu = TrafficLight("F_pass", state=etat)
        assert feu.can_pass() is passage_autorise

    def test_reset_remet_a_red_et_timer_zero(self, feu_standard: TrafficLight):
        """reset() force l'état à RED et remet le timer à 0."""
        feu_standard.update(15.0)  # passe à GREEN avec timer = 5.0
        assert feu_standard.get_state() == "GREEN"
        assert feu_standard.timer == pytest.approx(5.0)

        feu_standard.reset()
        assert feu_standard.get_state() == "RED"
        assert feu_standard.timer == pytest.approx(0.0)
        assert feu_standard.can_pass() is False


# ---------------------------------------------------------------------------
# 11, 12, 13, 14. Intégration avec Vehicule, Route et Simulation
# ---------------------------------------------------------------------------


class TestIntegrationSimulateurFeux:
    """Tests du comportement des véhicules et de la simulation avec un feu."""

    def test_vehicule_bloque_sur_feu_rouge(self, route_avec_feu: Route):
        """Face à un feu RED, le véhicule ne peut pas avancer."""
        v = Vehicule("V1", position=1.0, vitesse=72.0)
        route_avec_feu.ajouter_vehicule(v)

        route_avec_feu.mettre_a_jour_vehicules(5.0)  # RED pendant ce pas (durée 10 s)
        assert v.position == pytest.approx(1.0)
        assert route_avec_feu.traffic_light.get_state() == "RED"

    def test_vehicule_bloque_sur_feu_orange(self):
        """Face à un feu ORANGE, le véhicule ne peut pas avancer."""
        feu = TrafficLight("F_orange", state="ORANGE", orange_duration=10.0)
        route = Route("A1", longueur=10.0, limite_vitesse=90.0, traffic_light=feu)
        v = Vehicule("V1", position=2.0, vitesse=72.0)
        route.ajouter_vehicule(v)

        route.mettre_a_jour_vehicules(5.0)
        assert v.position == pytest.approx(2.0)

    def test_vehicule_avance_sur_feu_vert(self):
        """Face à un feu GREEN, le véhicule avance normalement."""
        feu = TrafficLight("F_vert", state="GREEN", green_duration=120.0)
        route = Route("A1", longueur=10.0, limite_vitesse=90.0, traffic_light=feu)
        v = Vehicule("V1", position=0.0, vitesse=36.0)
        route.ajouter_vehicule(v)

        route.mettre_a_jour_vehicules(100.0)  # 36 * 100 / 3600 = 1.0 km
        assert v.position == pytest.approx(1.0)

    def test_appel_direct_vehicule_avancer_respecte_feu(self, route_avec_feu: Route):
        """Vehicule.avancer() respecte aussi le feu de route_actuelle."""
        v = Vehicule("V1", position=0.0, vitesse=36.0)
        route_avec_feu.ajouter_vehicule(v)

        v.avancer(100.0)  # Feu RED -> bloqué
        assert v.position == pytest.approx(0.0)

        route_avec_feu.traffic_light.change_state()  # Passe à GREEN
        v.avancer(100.0)  # Feu GREEN -> avance de 1.0 km
        assert v.position == pytest.approx(1.0)

    def test_reprise_deplacement_quand_feu_redevient_vert(self):
        """Un véhicule arrêté au rouge puis à l'orange reprend au retour au vert."""
        feu = TrafficLight(
            "F_cycle",
            state="RED",
            red_duration=10.0,
            green_duration=10.0,
            orange_duration=10.0,
        )
        route = Route("A1", longueur=10.0, limite_vitesse=90.0, traffic_light=feu)
        v = Vehicule("V1", position=0.0, vitesse=36.0)
        route.ajouter_vehicule(v)

        sim = Simulation([route])
        historique = sim.lancer(n_tours=5, delta_t=10.0)

        # Tour 1 (RED) -> immobile (0.0), feu passe à GREEN
        # Tour 2 (GREEN) -> avance (+0.1 km), feu passe à ORANGE
        # Tour 3 (ORANGE) -> immobile (0.1), feu passe à RED
        # Tour 4 (RED) -> immobile (0.1), feu passe à GREEN
        # Tour 5 (GREEN) -> reprend (+0.1 km -> 0.2), feu passe à ORANGE
        positions = [tour["vehicules"][0]["position"] for tour in historique]
        assert positions == pytest.approx([0.0, 0.1, 0.1, 0.1, 0.2])

    def test_route_sans_feu_fonctionne_normalement(self):
        """Sans feu associé, le comportement normal reste inchangé."""
        route = Route("R_libre", longueur=10.0, limite_vitesse=90.0)
        v = Vehicule("V1", position=0.0, vitesse=36.0)
        route.ajouter_vehicule(v)

        route.mettre_a_jour_vehicules(100.0)
        assert v.position == pytest.approx(1.0)

    def test_associer_feu_validation_type(self):
        """Route refuse un objet qui n'est pas un TrafficLight."""
        route = Route("A1", longueur=10.0, limite_vitesse=90.0)
        with pytest.raises(TypeError, match="TrafficLight"):
            route.associer_feu("pas un feu")  # type: ignore[arg-type]

        with pytest.raises(TypeError, match="TrafficLight"):
            Route("A2", longueur=10.0, limite_vitesse=90.0, traffic_light=123)  # type: ignore[arg-type]
