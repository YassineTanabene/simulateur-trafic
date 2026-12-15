
class Simulateur:
    def __init__(self, reseau):
        self.reseau = reseau
        self.historique = []

    def lancer_simulation(self, n_tours, delta_t, afficher=True):
        """Lance la simulation pendant plusieurs tours."""

        if n_tours < 0:
            raise ValueError("Le nombre de tours doit être positif ou nul.")

        if delta_t < 0:
            raise ValueError("La durée doit être positive ou nulle.")

        if afficher:
            print("===== DÉBUT DE LA SIMULATION =====")

        for tour in range(1, n_tours + 1):
            self.reseau.simuler_trafic(delta_t)

            etat = {
                "tour": tour,
                "vehicules": [
                    {
                        "identifiant": vehicule.identifiant,
                        "position": vehicule.position,
                        "vitesse": vehicule.vitesse,
                        "route": route.nom,
                    }
                    for route in self.reseau.routes
                    for vehicule in route.vehicules
                ],
            }

            self.historique.append(etat)

            if afficher:
                print(f"\n--- Tour {tour} ---")
                self.reseau.afficher_etat()

        if afficher:
            print("\n===== FIN DE LA SIMULATION =====")

        return self.historique
