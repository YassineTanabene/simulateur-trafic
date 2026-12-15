"""
Module vehicule.

Définit la classe :class:`Vehicule` qui représente un véhicule circulant
sur un réseau routier simulé.

Unités
------
- Position  : kilomètres (km)
- Vitesse   : kilomètres par heure (km/h)
- Durée     : secondes (s)

La formule de déplacement utilisée est ::

    distance_km = vitesse_kmh * delta_t_secondes / 3600
"""

from __future__ import annotations


class Vehicule:
    """Représente un véhicule en déplacement sur le réseau routier.

    Un véhicule est identifié de façon unique par son identifiant.
    Sa position est exprimée en kilomètres et sa vitesse en km/h.
    La position initiale doit être non négative, la vitesse initiale
    également.

    Attributes
    ----------
    identifiant : str
        Identifiant unique et non vide du véhicule.
    position : float
        Position courante du véhicule en kilomètres (>= 0).
    vitesse : float
        Vitesse du véhicule en km/h (>= 0).
    route_actuelle : Route | None
        Route sur laquelle circule le véhicule, ou ``None`` si le
        véhicule n'est affecté à aucune route.

    Examples
    --------
    Créer un véhicule et le faire avancer :

    >>> v = Vehicule("V1", position=0.0, vitesse=90.0)
    >>> v.avancer(3600)  # 1 heure → 90 km
    >>> v.position
    90.0

    >>> v2 = Vehicule("V2", position=0.0, vitesse=0.0)
    >>> v2.avancer(60)
    >>> v2.position
    0.0
    """

    def __init__(
        self,
        identifiant: str,
        position: float = 0.0,
        vitesse: float = 0.0,
        route_actuelle=None,
    ) -> None:
        """Initialise le véhicule avec ses paramètres de départ.

        Args:
            identifiant (str): Identifiant unique et non vide du véhicule.
            position (float): Position initiale en kilomètres, >= 0.
                Defaults à 0.0.
            vitesse (float): Vitesse initiale en km/h, >= 0.
                Defaults à 0.0.
            route_actuelle (Route | None): Route d'affectation initiale.
                Defaults à None.

        Raises:
            TypeError: Si ``identifiant`` n'est pas une chaîne de
                caractères, ou si ``position`` ou ``vitesse`` ne sont
                pas des nombres (int ou float).
            ValueError: Si ``identifiant`` est vide, si ``position`` est
                négative, ou si ``vitesse`` est négative.
        """
        # Validation de l'identifiant
        if not isinstance(identifiant, str):
            raise TypeError(
                f"L'identifiant doit être une chaîne de caractères, "
                f"reçu : {type(identifiant).__name__!r}."
            )
        if not identifiant.strip():
            raise ValueError("L'identifiant du véhicule ne peut pas être vide.")

        # Validation de la position
        if not isinstance(position, (int, float)):
            raise TypeError(
                f"La position doit être un nombre (int ou float), "
                f"reçu : {type(position).__name__!r}."
            )
        if position < 0:
            raise ValueError(
                f"La position initiale doit être >= 0, reçu : {position}."
            )

        # Validation de la vitesse
        if not isinstance(vitesse, (int, float)):
            raise TypeError(
                f"La vitesse doit être un nombre (int ou float), "
                f"reçu : {type(vitesse).__name__!r}."
            )
        if vitesse < 0:
            raise ValueError(
                f"La vitesse initiale doit être >= 0, reçu : {vitesse}."
            )

        self.identifiant: str = identifiant
        self.position: float = float(position)
        self.vitesse: float = float(vitesse)
        self.route_actuelle = route_actuelle

    def avancer(self, delta_t: float) -> None:
        """Déplace le véhicule pendant une durée donnée.

        La distance parcourue est calculée selon la formule ::

            distance_km = vitesse_kmh * delta_t_secondes / 3600

        Si le véhicule est sur une route, sa position est bornée à la
        longueur de cette route (le véhicule s'arrête en bout de route).
        Une durée nulle est acceptée (aucun déplacement).

        Args:
            delta_t (float): Durée du déplacement en secondes, >= 0.

        Raises:
            TypeError: Si ``delta_t`` n'est pas un nombre (int ou float).
            ValueError: Si ``delta_t`` est strictement négatif.

        Examples:
            >>> v = Vehicule("V1", position=0.0, vitesse=90.0)
            >>> v.avancer(3600)
            >>> v.position
            90.0

            >>> v2 = Vehicule("V2", position=5.0, vitesse=60.0)
            >>> v2.avancer(0)
            >>> v2.position
            5.0
        """
        if not isinstance(delta_t, (int, float)) or isinstance(delta_t, bool):
            raise TypeError(
                f"La durée doit être un nombre (int ou float), "
                f"reçu : {type(delta_t).__name__!r}."
            )
        if delta_t < 0:
            raise ValueError(
                f"La durée doit être >= 0, reçu : {delta_t}."
            )

        if self.route_actuelle is not None:
            feu = getattr(self.route_actuelle, "traffic_light", None)
            if feu is not None and not feu.can_pass():
                return

        self.position += self.vitesse * delta_t / 3600

        # Borner la position à la longueur de la route si applicable
        if self.route_actuelle is not None:
            self.position = min(self.position, self.route_actuelle.longueur)

    def changer_de_route(self, nouvelle_route) -> None:
        """Transfère le véhicule vers une nouvelle route.

        Le véhicule est retiré de sa route actuelle (si applicable),
        affecté à la nouvelle route et sa position est remise à zéro.
        Si ``nouvelle_route`` est ``None``, le véhicule est simplement
        retiré de sa route actuelle.

        Args:
            nouvelle_route (Route | None): La nouvelle route à rejoindre,
                ou ``None`` pour retirer le véhicule de toute route.
        """
        if self.route_actuelle is not None:
            if self in self.route_actuelle.vehicules:
                self.route_actuelle.vehicules.remove(self)

        self.route_actuelle = nouvelle_route
        self.position = 0.0

        if nouvelle_route is not None:
            nouvelle_route.ajouter_vehicule(self)

    def __repr__(self) -> str:
        """Retourne une représentation officielle du véhicule."""
        return (
            f"Vehicule(identifiant={self.identifiant!r}, "
            f"position={self.position!r}, "
            f"vitesse={self.vitesse!r})"
        )

    def __str__(self) -> str:
        """Retourne une représentation lisible du véhicule."""
        return (
            f"Véhicule {self.identifiant} | "
            f"Position : {self.position:.2f} km | "
            f"Vitesse : {self.vitesse:.2f} km/h"
        )
