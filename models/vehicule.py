
class Vehicule:
    def __init__(self, identifiant, position=0.0, vitesse=0.0, route_actuelle=None):
        self.identifiant = identifiant
        self.position = position
        self.vitesse = vitesse
        self.route_actuelle = route_actuelle

    def avancer(self, delta_t):
        """Fait avancer le véhicule pendant delta_t secondes."""
        if delta_t < 0:
            raise ValueError("delta_t doit être positif ou nul.")

        self.position += self.vitesse * delta_t / 3600

        if self.route_actuelle is not None:
            self.position = min(self.position, self.route_actuelle.longueur)

    def changer_de_route(self, nouvelle_route):
        """Déplace le véhicule vers une nouvelle route."""
        if self.route_actuelle is not None:
            if self in self.route_actuelle.vehicules:
                self.route_actuelle.vehicules.remove(self)

        self.route_actuelle = nouvelle_route
        self.position = 0.0

        if nouvelle_route is not None:
            nouvelle_route.ajouter_vehicule(self)

    def __str__(self):
        return (
            f"Véhicule {self.identifiant} | "
            f"Position : {self.position:.2f} km | "
            f"Vitesse : {self.vitesse:.2f} km/h"
        )
