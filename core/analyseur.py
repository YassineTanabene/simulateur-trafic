
class Analyseur:
    def __init__(self, reseau):
        self.reseau = reseau

    def calculer_vitesse_moyenne(self):
        """Calcule la vitesse moyenne des véhicules du réseau."""
        vehicules = [
            vehicule
            for route in self.reseau.routes
            for vehicule in route.vehicules
        ]

        if not vehicules:
            return 0.0

        return sum(v.vitesse for v in vehicules) / len(vehicules)

    def detecter_congestions(self):
        """Détecte les routes dont le nombre de véhicules est élevé."""
        congestions = []

        for route in self.reseau.routes:
            capacite_estimee = max(1, int(route.longueur * 5))

            if len(route.vehicules) >= capacite_estimee:
                congestions.append(route.nom)

        return congestions

    def calculer_temps_parcours(self, route):
        """Estime le temps de parcours en minutes."""
        if route.limite_vitesse <= 0:
            return 0.0

        return (route.longueur / route.limite_vitesse) * 60

    def afficher_statistiques(self):
        """Affiche les statistiques du réseau."""
        print("\n===== STATISTIQUES DU TRAFIC =====")

        vitesse_moyenne = self.calculer_vitesse_moyenne()
        congestions = self.detecter_congestions()

        print(f"Vitesse moyenne : {vitesse_moyenne:.2f} km/h")

        if congestions:
            print("Routes congestionnées :", ", ".join(congestions))
        else:
            print("Aucune congestion détectée.")

        print("\nTemps de parcours estimés :")

        for route in self.reseau.routes:
            temps = self.calculer_temps_parcours(route)
            print(f"{route.nom} : {temps:.2f} minutes")
