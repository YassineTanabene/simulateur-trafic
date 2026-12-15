"""
Module simulation.

Définit la classe :class:`Simulation` qui orchestre le déroulement
de la simulation de trafic sur un réseau de routes.

La simulation procède par *tours* : à chaque tour, chaque route appelle
:meth:`~simulateur.route.Route.mettre_a_jour_vehicules` avec un pas de
temps fixe ``delta_t`` (en secondes). L'état de chaque véhicule est
enregistré dans un historique retourné en fin de simulation.

Règles documentées
------------------
- ``n_tours`` doit être un entier >= 0. Zéro tour est accepté : la
  simulation ne fait rien mais retourne un historique vide.
- ``delta_t`` doit être un nombre (int ou float) >= 0.
- Les valeurs négatives sont rejetées par :class:`ValueError`.
- Les types incompatibles sont rejetés par :class:`TypeError`.
- La liste de routes peut être vide : la simulation s'exécute sans
  effet sur les positions.

Unités
------
- delta_t : secondes (s)
"""

from __future__ import annotations

from typing import Any

from simulateur.route import Route


class Simulation:
    """Orchestre la simulation de trafic sur un ensemble de routes.

    La simulation prend une liste de routes et fait évoluer les
    véhicules de chacune sur un nombre de tours donné, avec un
    pas de temps fixe. Elle enregistre l'état de tous les véhicules
    après chaque tour dans un historique structuré.

    Attributes
    ----------
    routes : list[Route]
        Liste des routes incluses dans la simulation.
    historique : list[dict]
        Historique des états enregistrés tour par tour. Initialement
        vide, il est peuplé lors de l'appel à :meth:`lancer`.

    Examples
    --------
    Simulation sur 2 tours avec un véhicule :

    >>> from simulateur.vehicule import Vehicule
    >>> from simulateur.route import Route
    >>> from simulateur.simulation import Simulation
    >>> v = Vehicule("V1", position=0.0, vitesse=36.0)
    >>> r = Route("A1", longueur=10.0, limite_vitesse=90.0)
    >>> r.ajouter_vehicule(v)
    >>> sim = Simulation([r])
    >>> historique = sim.lancer(n_tours=2, delta_t=100)
    >>> len(historique)
    2
    >>> historique[0]["tour"]
    1
    """

    def __init__(self, routes: list[Route]) -> None:
        """Initialise la simulation avec la liste des routes.

        Args:
            routes (list[Route]): Liste des routes à simuler.
                Peut être vide (la simulation sera sans effet).

        Raises:
            TypeError: Si ``routes`` n'est pas une liste ou si l'un
                de ses éléments n'est pas une instance de
                :class:`~simulateur.route.Route`.
        """
        if not isinstance(routes, list):
            raise TypeError(
                f"'routes' doit être une liste, "
                f"reçu : {type(routes).__name__!r}."
            )
        for i, element in enumerate(routes):
            if not isinstance(element, Route):
                raise TypeError(
                    f"Chaque élément de 'routes' doit être une instance de Route. "
                    f"Élément à l'index {i} : {type(element).__name__!r}."
                )

        self.routes: list[Route] = routes
        self.historique: list[dict[str, Any]] = []

    def lancer(self, n_tours: int, delta_t: float) -> list[dict[str, Any]]:
        """Lance la simulation pendant ``n_tours`` tours.

        À chaque tour, toutes les routes mettent à jour leurs véhicules
        avec le pas de temps ``delta_t``. L'état de chaque véhicule
        est capturé après chaque tour et ajouté à l'historique.

        Zéro tour est accepté : la méthode retourne immédiatement un
        historique vide sans modifier les positions.

        L'historique est **réinitialisé** à chaque appel à ``lancer``
        (les résultats d'un appel précédent sont écrasés).

        Args:
            n_tours (int): Nombre de tours à simuler, >= 0.
            delta_t (float): Pas de temps en secondes par tour, >= 0.

        Returns:
            list[dict]: Historique de la simulation. Chaque entrée est
            un dictionnaire avec les clés :

            - ``"tour"`` (int) : numéro du tour (commence à 1) ;
            - ``"vehicules"`` (list[dict]) : liste des états de chaque
              véhicule contenant ``"identifiant"``, ``"position"``,
              ``"vitesse"`` et ``"route"``.

        Raises:
            TypeError: Si ``n_tours`` n'est pas un entier, ou si
                ``delta_t`` n'est pas un nombre (int ou float).
            ValueError: Si ``n_tours`` est strictement négatif, ou si
                ``delta_t`` est strictement négatif.

        Examples:
            >>> from simulateur.vehicule import Vehicule
            >>> from simulateur.route import Route
            >>> from simulateur.simulation import Simulation
            >>> v = Vehicule("V1", position=0.0, vitesse=36.0)
            >>> r = Route("A1", longueur=10.0, limite_vitesse=90.0)
            >>> r.ajouter_vehicule(v)
            >>> sim = Simulation([r])
            >>> hist = sim.lancer(n_tours=0, delta_t=60)
            >>> hist
            []
        """
        # Validation de n_tours
        if not isinstance(n_tours, int):
            raise TypeError(
                f"'n_tours' doit être un entier, "
                f"reçu : {type(n_tours).__name__!r}."
            )
        if n_tours < 0:
            raise ValueError(
                f"'n_tours' doit être >= 0, reçu : {n_tours}."
            )

        # Validation de delta_t
        if not isinstance(delta_t, (int, float)):
            raise TypeError(
                f"'delta_t' doit être un nombre (int ou float), "
                f"reçu : {type(delta_t).__name__!r}."
            )
        if delta_t < 0:
            raise ValueError(
                f"'delta_t' doit être >= 0, reçu : {delta_t}."
            )

        # Réinitialisation de l'historique
        self.historique = []

        for tour in range(1, n_tours + 1):
            # Mise à jour de toutes les routes
            for route in self.routes:
                route.mettre_a_jour_vehicules(delta_t)

            # Capture de l'état de tous les véhicules
            etat_vehicules: list[dict[str, Any]] = [
                {
                    "identifiant": vehicule.identifiant,
                    "position": vehicule.position,
                    "vitesse": vehicule.vitesse,
                    "route": route.nom,
                }
                for route in self.routes
                for vehicule in route.vehicules
            ]

            self.historique.append({"tour": tour, "vehicules": etat_vehicules})

        return self.historique

    def __repr__(self) -> str:
        """Retourne une représentation officielle de la simulation."""
        return (
            f"Simulation(routes={self.routes!r}, "
            f"n_tours_effectues={len(self.historique)})"
        )

    def __str__(self) -> str:
        """Retourne une représentation lisible de la simulation."""
        return (
            f"Simulation | "
            f"Routes : {len(self.routes)} | "
            f"Tours effectués : {len(self.historique)}"
        )
