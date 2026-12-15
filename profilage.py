
import cProfile
import pstats

from main import charger_reseau
from core.simulateur import Simulateur
from core.analyseur import Analyseur


def execution():
    # Chargement du réseau
    reseau = charger_reseau("data/config_reseau.json")

    # Création du simulateur
    simulateur = Simulateur(reseau)

    # Simulation de 1000 tours sans affichage
    simulateur.lancer_simulation(
        n_tours=1000,
        delta_t=60,
        afficher=False
    )

    # Analyse des statistiques
    analyseur = Analyseur(reseau)
    analyseur.afficher_statistiques()


if __name__ == "__main__":
    profiler = cProfile.Profile()

    # Démarrage du profilage
    profiler.enable()

    execution()

    # Arrêt du profilage
    profiler.disable()

    # Analyse des performances
    statistiques = pstats.Stats(profiler)
    statistiques.sort_stats("cumulative")

    # Affichage des 20 fonctions les plus coûteuses
    statistiques.print_stats(20)

    # Sauvegarde du profil
    profiler.dump_stats("profilage.prof")
