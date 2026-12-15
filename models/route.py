
class Route:
    def __init__(self, nom, longueur, limite_vitesse):
        if longueur <= 0:
            raise ValueError("La longueur doit être positive.")

        if limite_vitesse <= 0:
            raise ValueError("La limite de vitesse doit être positive.")

        self.nom = nom
        self.longueur = longueur
        self.limite_vitesse = limite_vitesse
        self.vehicules = []

    def ajouter_vehicule(self, vehicule):
        """Ajoute un véhicule à la route."""
        if vehicule not in self.vehicules:
            self.vehicules.append(vehicule)
            vehicule.route_actuelle = self

            if vehicule.position > self.longueur:
                vehicule.position = self.longueur

    def mettre_a_jour_vehicules(self, delta_t):
        """Fait avancer tous les véhicules présents sur la route."""
        for vehicule in self.vehicules[:]:
            vehicule.avancer(delta_t)

    def __str__(self):
        return (
            f"Route {self.nom} | "
            f"Longueur : {self.longueur} km | "
            f"Limite : {self.limite_vitesse} km/h | "
            f"Véhicules : {len(self.vehicules)}"
        )
