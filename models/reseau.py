
class Intersection:
    """Représente une intersection entre plusieurs routes."""

    def __init__(self, nom, routes, positions=None):
        self.nom = nom
        self.routes = routes
        self.positions = positions or {}

    def __str__(self):
        return (
            f"Intersection {self.nom} | "
            f"Routes : {', '.join(self.routes)}"
        )


class ReseauRoutier:
    """Gère les routes et les intersections du réseau."""

    def __init__(self):
        self.routes = []
        self.intersections = []

    def ajouter_route(self, route):
        """Ajoute une route au réseau."""
        if route not in self.routes:
            self.routes.append(route)

    def ajouter_intersection(self, intersection):
        """Ajoute une intersection au réseau."""
        if intersection not in self.intersections:
            self.intersections.append(intersection)

    def simuler_trafic(self, delta_t):
        """Fait avancer les véhicules sur toutes les routes."""
        for route in self.routes:
            route.mettre_a_jour_vehicules(delta_t)

    def afficher_etat(self):
        """Affiche l'état général du réseau."""
        print("===== ÉTAT DU RÉSEAU ROUTIER =====")
        print(f"Nombre de routes : {len(self.routes)}")
        print(f"Nombre d'intersections : {len(self.intersections)}")

        for intersection in self.intersections:
            print(intersection)

        for route in self.routes:
            print(route)

            for vehicule in route.vehicules:
                print(f"  {vehicule}")
