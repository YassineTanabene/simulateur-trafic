
import unittest

from models.vehicule import Vehicule
from models.route import Route
from models.reseau import ReseauRoutier
from core.simulateur import Simulateur


class TestSimulateur(unittest.TestCase):

    def setUp(self):
        self.route = Route("A1", 10, 90)
        self.vehicule = Vehicule("V001", 0, 60)
        self.route.ajouter_vehicule(self.vehicule)

        self.reseau = ReseauRoutier()
        self.reseau.ajouter_route(self.route)

        self.simulateur = Simulateur(self.reseau)

    def test_avancer_vehicule(self):
        self.vehicule.avancer(60)
        self.assertAlmostEqual(self.vehicule.position, 1.0)

    def test_lancer_simulation(self):
        historique = self.simulateur.lancer_simulation(3, 60)
        self.assertEqual(len(historique), 3)
        self.assertAlmostEqual(self.vehicule.position, 3.0)

    def test_route_dans_reseau(self):
        self.assertEqual(len(self.reseau.routes), 1)


import pytest


class FauxReseau:
    def simuler_trafic(self, delta_t):
        pass

    def afficher_etat(self):
        pass


def test_lancer_simulation_nombre_tours_negatif():
    simulateur = Simulateur(FauxReseau())

    with pytest.raises(ValueError):
        simulateur.lancer_simulation(-1, 1)


def test_lancer_simulation_delta_t_negatif():
    simulateur = Simulateur(FauxReseau())

    with pytest.raises(ValueError):
        simulateur.lancer_simulation(1, -1)

if __name__ == "__main__":
    unittest.main()
