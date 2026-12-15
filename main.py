
import json
from pathlib import Path

from models import reseau
from models.vehicule import Vehicule
from models.route import Route
from models.reseau import ReseauRoutier, Intersection
from core.simulateur import Simulateur
from core.analyseur import Analyseur
from out.affichage import afficher_positions
from out.export import exporter_csv, exporter_json
from out.carte import afficher_carte


def charger_reseau(fichier_config):
    """Construit le réseau à partir d'un fichier JSON."""

    try:
        with open(fichier_config, "r", encoding="utf-8") as fichier:
            config = json.load(fichier)

    except FileNotFoundError:
        raise FileNotFoundError(
            f"Fichier de configuration introuvable : {fichier_config}"
        )

    except json.JSONDecodeError as e:
        raise ValueError(
            f"Le fichier JSON est mal formé : {e}"
        ) from e

    try:
        reseau = ReseauRoutier()
        routes = {}

        # 1. Création des routes
        for donnees in config["routes"]:
            route = Route(
                donnees["nom"],
                donnees["longueur"],
                donnees["limite_vitesse"]
            )

            reseau.ajouter_route(route)
            routes[route.nom] = route

        # 2. Création des intersections
        for donnees in config.get("intersections", []):
            noms_routes = donnees["routes"]

            for nom_route in noms_routes:
                if nom_route not in routes:
                    raise ValueError(
                        f"Route inconnue dans l'intersection "
                        f"{donnees['nom']} : {nom_route}"
                    )

            positions = {
                nom_route: donnees[f"position_{nom_route}"]
                for nom_route in noms_routes
                if f"position_{nom_route}" in donnees
            }

            intersection = Intersection(
                nom=donnees["nom"],
                routes=noms_routes,
                positions=positions
            )

            reseau.ajouter_intersection(intersection)

        # 3. Création des véhicules
        for donnees in config["vehicules"]:
            nom_route = donnees["route"]

            if nom_route not in routes:
                raise ValueError(
                    f"Route inconnue pour le véhicule "
                    f"{donnees['identifiant']} : {nom_route}"
                )

            vehicule = Vehicule(
                donnees["identifiant"],
                donnees["position"],
                donnees["vitesse"]
            )

            routes[nom_route].ajouter_vehicule(vehicule)

        return reseau

    except KeyError as e:
        raise ValueError(
            f"Clé obligatoire manquante dans la configuration : {e}"
        ) from e


def main():
    """Point d'entrée principal de l'application."""

    fichier_config = Path("data/config_reseau.json")

    # Chargement du réseau
    reseau = charger_reseau(fichier_config)

    # Affichage du nombre de routes et d'intersections
    print("===== CONFIGURATION DU RÉSEAU =====")
    print(f"Nombre de routes : {len(reseau.routes)}")
    print(f"Nombre d'intersections : {len(reseau.intersections)}")

    for intersection in reseau.intersections:
        print(intersection)

    # Simulation
    simulateur = Simulateur(reseau)

    historique = simulateur.lancer_simulation(
        n_tours=10,
        delta_t=60
    )

    # Analyse des statistiques
    analyseur = Analyseur(reseau)
    analyseur.afficher_statistiques()

    # Export des résultats
    exporter_csv(historique)
    exporter_json(historique)

    

    # Affichage graphique
    afficher_positions(historique)
    
    # Génération de la carte interactive
    afficher_carte(reseau)

if __name__ == "__main__":
    main()
