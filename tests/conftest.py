
import pytest

from models.route import Route
from models.vehicule import Vehicule


@pytest.fixture
def route_valide():
    """Crée une route valide pour les tests."""
    return Route("Route_Test", 10, 90)


@pytest.fixture
def vehicule_valide():
    """Crée un véhicule valide pour les tests."""
    return Vehicule("V001", position=2.0, vitesse=60.0)
