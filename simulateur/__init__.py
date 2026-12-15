"""
Package simulateur_trafic.

Ce package fournit les outils nécessaires pour simuler le déplacement
de véhicules sur un réseau routier simplifié.

Modules
-------
vehicule : Définit la classe Vehicule représentant un véhicule en mouvement.
route    : Définit la classe Route représentant une route et ses véhicules.
simulation : Définit la classe Simulation orchestrant le déroulement de la simulation.

Unités utilisées
----------------
- Positions et longueurs : kilomètres (km)
- Vitesses              : kilomètres par heure (km/h)
- Durées               : secondes (s)

Exemple minimal
---------------
>>> from simulateur.vehicule import Vehicule
>>> from simulateur.route import Route
>>> from simulateur.simulation import Simulation
>>> v = Vehicule("V1", position=0.0, vitesse=90.0)
>>> r = Route("A1", longueur=10.0, limite_vitesse=90.0)
>>> r.ajouter_vehicule(v)
>>> sim = Simulation([r])
>>> historique = sim.lancer(n_tours=1, delta_t=3600)
>>> round(v.position, 2)
10.0
"""

from simulateur.vehicule import Vehicule
from simulateur.route import Route
from simulateur.simulation import Simulation
from simulateur.traffic_lights import TrafficLight

__all__ = ["Vehicule", "Route", "Simulation", "TrafficLight"]
__version__ = "1.0.0"
__author__ = "TP2 - Documentation et tests unitaires"
