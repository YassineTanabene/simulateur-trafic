"""
Module route.

Définit la classe :class:`Route` qui représente une route du réseau
routier et gère la collection de véhicules qui y circulent.

Unités
------
- Longueur       : kilomètres (km)
- Limite de vitesse : kilomètres par heure (km/h)
- Durée (delta_t) : secondes (s)

Règles appliquées
-----------------
- La longueur doit être strictement positive.
- La limite de vitesse doit être strictement positive.
- Le nom de la route ne peut pas être vide.
- Un même véhicule ne peut pas être ajouté deux fois (pas de doublons).
- Lorsqu'un véhicule est ajouté et que sa position dépasse la longueur
  de la route, sa position est ramenée à la longueur.
- Pendant la mise à jour (``mettre_a_jour_vehicules``), la borne
  est gérée par :meth:`Vehicule.avancer` via ``route_actuelle``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from simulateur.traffic_lights import TrafficLight
    from simulateur.vehicule import Vehicule


class Route:
    """Représente une route du réseau routier.

    Une route possède un nom unique, une longueur et une limite de
    vitesse. Elle maintient une liste ordonnée de véhicules sans
    doublons. Lors d'un appel à :meth:`mettre_a_jour_vehicules`,
    chaque véhicule avance selon sa vitesse propre, mais sa position
    est bornée par la longueur de la route (comportement géré par
    :class:`~simulateur.vehicule.Vehicule`).

    Attributes
    ----------
    nom : str
        Nom non vide identifiant la route.
    longueur : float
        Longueur de la route en kilomètres (> 0).
    limite_vitesse : float
        Limite de vitesse en km/h (> 0).
    vehicules : list[Vehicule]
        Liste des véhicules présents sur cette route.

    Examples
    --------
    >>> from simulateur.vehicule import Vehicule
    >>> r = Route("A1", longueur=10.0, limite_vitesse=90.0)
    >>> v = Vehicule("V1", position=0.0, vitesse=90.0)
    >>> r.ajouter_vehicule(v)
    >>> len(r.vehicules)
    1
    >>> r.mettre_a_jour_vehicules(3600)  # 1 heure
    >>> v.position
    10.0
    """

    def __init__(
        self,
        nom: str,
        longueur: float,
        limite_vitesse: float,
        traffic_light: TrafficLight | None = None,
    ) -> None:
        """Initialise la route avec ses caractéristiques.

        Args:
            nom (str): Nom non vide de la route.
            longueur (float): Longueur de la route en kilomètres,
                strictement positive.
            limite_vitesse (float): Limite de vitesse en km/h,
                strictement positive.
            traffic_light (TrafficLight | None): Feu de circulation
                optionnel associé à cette route. Defaults à None.

        Raises:
            TypeError: Si ``nom`` n'est pas une chaîne, si
                ``longueur`` ou ``limite_vitesse`` ne sont pas des
                nombres (int ou float), ou si ``traffic_light`` n'est
                pas une instance de :class:`~simulateur.traffic_lights.TrafficLight`.
            ValueError: Si ``nom`` est vide, si ``longueur`` <= 0,
                ou si ``limite_vitesse`` <= 0.
        """
        # Validation du nom
        if not isinstance(nom, str):
            raise TypeError(
                f"Le nom de la route doit être une chaîne de caractères, "
                f"reçu : {type(nom).__name__!r}."
            )
        if not nom.strip():
            raise ValueError("Le nom de la route ne peut pas être vide.")

        # Validation de la longueur
        if not isinstance(longueur, (int, float)):
            raise TypeError(
                f"La longueur doit être un nombre (int ou float), "
                f"reçu : {type(longueur).__name__!r}."
            )
        if longueur <= 0:
            raise ValueError(
                f"La longueur doit être strictement positive, reçu : {longueur}."
            )

        # Validation de la limite de vitesse
        if not isinstance(limite_vitesse, (int, float)):
            raise TypeError(
                f"La limite de vitesse doit être un nombre (int ou float), "
                f"reçu : {type(limite_vitesse).__name__!r}."
            )
        if limite_vitesse <= 0:
            raise ValueError(
                f"La limite de vitesse doit être strictement positive, "
                f"reçu : {limite_vitesse}."
            )

        self.nom: str = nom
        self.longueur: float = float(longueur)
        self.limite_vitesse: float = float(limite_vitesse)
        self.vehicules: list[Vehicule] = []
        self.traffic_light: TrafficLight | None = None
        if traffic_light is not None:
            self.associer_feu(traffic_light)

    def associer_feu(self, traffic_light: TrafficLight | None) -> None:
        """Associe ou dissocie un feu de circulation à la route.

        Args:
            traffic_light (TrafficLight | None): Le feu de circulation à
                associer, ou ``None`` pour retirer le feu existant.

        Raises:
            TypeError: Si ``traffic_light`` n'est ni ``None`` ni une
                instance de :class:`~simulateur.traffic_lights.TrafficLight`.
        """
        if traffic_light is not None:
            from simulateur.traffic_lights import TrafficLight as _TrafficLight

            if not isinstance(traffic_light, _TrafficLight):
                raise TypeError(
                    f"L'argument doit être une instance de TrafficLight, "
                    f"reçu : {type(traffic_light).__name__!r}."
                )
        self.traffic_light = traffic_light

    def ajouter_vehicule(self, vehicule: Vehicule) -> None:
        """Ajoute un véhicule à la route s'il n'y est pas déjà.

        Si la position du véhicule dépasse la longueur de la route, elle
        est ramenée à la longueur. Le champ ``route_actuelle`` du
        véhicule est mis à jour pour pointer vers cette route.
        Un même objet véhicule ne peut pas être ajouté deux fois
        (pas de doublons basés sur l'identité de l'objet).

        Args:
            vehicule (Vehicule): Le véhicule à ajouter.

        Raises:
            TypeError: Si ``vehicule`` n'est pas une instance de
                :class:`~simulateur.vehicule.Vehicule`.
        """
        from simulateur.vehicule import Vehicule as _Vehicule

        if not isinstance(vehicule, _Vehicule):
            raise TypeError(
                f"L'argument doit être une instance de Vehicule, "
                f"reçu : {type(vehicule).__name__!r}."
            )

        if vehicule not in self.vehicules:
            self.vehicules.append(vehicule)
            vehicule.route_actuelle = self

            # Borner la position à la longueur de la route
            if vehicule.position > self.longueur:
                vehicule.position = self.longueur

    def mettre_a_jour_vehicules(self, delta_t: float) -> None:
        """Fait avancer tous les véhicules présents sur la route.

        Chaque véhicule appelle :meth:`~simulateur.vehicule.Vehicule.avancer`
        avec ``delta_t``. La borne de fin de route est gérée par la
        méthode ``avancer`` du véhicule via ``route_actuelle``.
        Si la route est vide, aucune action n'est effectuée.
        Une durée nulle est acceptée (aucun déplacement).

        Args:
            delta_t (float): Durée du pas de temps en secondes, >= 0.

        Raises:
            TypeError: Si ``delta_t`` n'est pas un nombre.
            ValueError: Si ``delta_t`` est strictement négatif.
        """
        if not isinstance(delta_t, (int, float)):
            raise TypeError(
                f"La durée doit être un nombre (int ou float), "
                f"reçu : {type(delta_t).__name__!r}."
            )
        if delta_t < 0:
            raise ValueError(
                f"La durée doit être >= 0, reçu : {delta_t}."
            )

        if self.traffic_light is None or self.traffic_light.can_pass():
            for vehicule in self.vehicules[:]:
                vehicule.avancer(delta_t)

        if self.traffic_light is not None:
            self.traffic_light.update(delta_t)

    def __repr__(self) -> str:
        """Retourne une représentation officielle de la route."""
        return (
            f"Route(nom={self.nom!r}, longueur={self.longueur!r}, "
            f"limite_vitesse={self.limite_vitesse!r})"
        )

    def __str__(self) -> str:
        """Retourne une représentation lisible de la route."""
        return (
            f"Route {self.nom} | "
            f"Longueur : {self.longueur} km | "
            f"Limite : {self.limite_vitesse} km/h | "
            f"Véhicules : {len(self.vehicules)}"
        )
