
from core.analyseur import Analyseur


from models.route import Route
from models.vehicule import Vehicule
from models.reseau import ReseauRoutier



class FauxReseau:
    routes = []


def test_vitesse_moyenne_reseau_vide():
    analyseur = Analyseur(FauxReseau())

    assert analyseur.calculer_vitesse_moyenne() == 0.0


def test_detecter_congestions_reseau_vide():
    analyseur = Analyseur(FauxReseau())

    assert analyseur.detecter_congestions() == []

def test_vitesse_moyenne_avec_vehicules():
    reseau = ReseauRoutier()
    route = Route("R1", 10, 90)
    route.ajouter_vehicule(Vehicule("V1", vitesse=60))
    route.ajouter_vehicule(Vehicule("V2", vitesse=120))
    reseau.ajouter_route(route)

    analyseur = Analyseur(reseau)

    assert analyseur.calculer_vitesse_moyenne() == 90


def test_calculer_temps_parcours():
    reseau = ReseauRoutier()
    analyseur = Analyseur(reseau)
    route = Route("R1", 10, 60)

    assert analyseur.calculer_temps_parcours(route) == 10


def test_detecter_congestions():
    reseau = ReseauRoutier()
    route = Route("R1", 1, 60)

    # Capacité estimée : max(1, int(1 * 5)) = 5
    for i in range(5):
        route.ajouter_vehicule(Vehicule(f"V{i}"))

    reseau.ajouter_route(route)
    analyseur = Analyseur(reseau)

    assert "R1" in analyseur.detecter_congestions()
