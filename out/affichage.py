
import matplotlib.pyplot as plt


def afficher_positions(historique):
    """Affiche l'évolution de la position des véhicules."""

    if not historique:
        print("Aucune donnée à afficher.")
        return

    identifiants = sorted({
        vehicule["identifiant"]
        for etat in historique
        for vehicule in etat["vehicules"]
    })

    for identifiant in identifiants:
        tours = []
        positions = []

        for etat in historique:
            for vehicule in etat["vehicules"]:
                if vehicule["identifiant"] == identifiant:
                    tours.append(etat["tour"])
                    positions.append(vehicule["position"])

        plt.plot(tours, positions, marker="o", label=identifiant)

    plt.title("Évolution de la position des véhicules")
    plt.xlabel("Tour de simulation")
    plt.ylabel("Position (km)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()
