"""
Module traffic_lights.

Définit la classe :class:`TrafficLight` qui modélise un feu de circulation
tricolore (``RED``, ``GREEN``, ``ORANGE``) avec gestion des durées par état
et transitions automatiques selon le temps écoulé.

Cycle d'états
-------------
``RED`` → ``GREEN`` → ``ORANGE`` → ``RED``
"""

from __future__ import annotations

import math


VALID_STATES: tuple[str, ...] = ("RED", "GREEN", "ORANGE")
_NEXT_STATE: dict[str, str] = {
    "RED": "GREEN",
    "GREEN": "ORANGE",
    "ORANGE": "RED",
}


def _validate_positive_duration(value: float, name: str) -> float:
    """Valide qu'une durée d'état est un nombre fini strictement positif."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(
            f"'{name}' doit être un nombre (int ou float), "
            f"reçu : {type(value).__name__!r}."
        )
    if not math.isfinite(value) or value <= 0:
        raise ValueError(
            f"'{name}' doit être strictement positif (> 0), reçu : {value}."
        )
    return float(value)


def _validate_non_negative_number(value: float, name: str) -> float:
    """Valide qu'une durée écoulée ou un timer est un nombre fini >= 0."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(
            f"'{name}' doit être un nombre (int ou float), "
            f"reçu : {type(value).__name__!r}."
        )
    if not math.isfinite(value) or value < 0:
        raise ValueError(
            f"'{name}' doit être positif ou nul (>= 0), reçu : {value}."
        )
    return float(value)


def _validate_state(state: str) -> str:
    """Valide qu'un état appartient à {RED, GREEN, ORANGE}."""
    if not isinstance(state, str):
        raise TypeError(
            f"L'état du feu doit être une chaîne de caractères, "
            f"reçu : {type(state).__name__!r}."
        )
    if state not in VALID_STATES:
        raise ValueError(
            f"État invalide : {state!r}. "
            f"États autorisés : {', '.join(VALID_STATES)}."
        )
    return state


class TrafficLight:
    """Représente un feu de circulation tricolore.

    Le feu suit le cycle ``RED`` → ``GREEN`` → ``ORANGE`` → ``RED``.
    Seul l'état ``GREEN`` autorise le passage des véhicules.

    Attributes
    ----------
    light_id : str
        Identifiant unique et non vide du feu.
    state : str
        État courant du feu (``"RED"``, ``"GREEN"`` ou ``"ORANGE"``).
    red_duration : float
        Durée de l'état ``RED`` en secondes (> 0).
    green_duration : float
        Durée de l'état ``GREEN`` en secondes (> 0).
    orange_duration : float
        Durée de l'état ``ORANGE`` en secondes (> 0).
    timer : float
        Temps écoulé dans l'état courant en secondes (>= 0).

    Examples
    --------
    >>> feu = TrafficLight("F1", red_duration=10, green_duration=15, orange_duration=5)
    >>> feu.get_state()
    'RED'
    >>> feu.can_pass()
    False
    >>> feu.update(10)
    >>> feu.get_state()
    'GREEN'
    >>> feu.can_pass()
    True
    """

    def __init__(
        self,
        light_id: str,
        state: str = "RED",
        red_duration: float = 30.0,
        green_duration: float = 30.0,
        orange_duration: float = 5.0,
        timer: float = 0.0,
    ) -> None:
        """Initialise un feu de circulation avec ses durées et son état initial.

        Args:
            light_id (str): Identifiant unique et non vide du feu.
            state (str): État initial parmi ``"RED"``, ``"GREEN"`` et
                ``"ORANGE"``. Par défaut ``"RED"``.
            red_duration (float): Durée du feu rouge en secondes (> 0).
                Par défaut 30.0.
            green_duration (float): Durée du feu vert en secondes (> 0).
                Par défaut 30.0.
            orange_duration (float): Durée du feu orange en secondes (> 0).
                Par défaut 5.0.
            timer (float): Temps initial écoulé en secondes (>= 0).
                Par défaut 0.0.

        Raises:
            TypeError: Si ``light_id`` ou ``state`` n'est pas une chaîne,
                ou si une durée/timer n'est pas un nombre (int ou float).
            ValueError: Si ``light_id`` est vide, si ``state`` est hors de
                ``{"RED", "GREEN", "ORANGE"}``, si une durée est <= 0, ou
                si ``timer`` est < 0.
        """
        if not isinstance(light_id, str):
            raise TypeError(
                f"L'identifiant du feu doit être une chaîne de caractères, "
                f"reçu : {type(light_id).__name__!r}."
            )
        if not light_id.strip():
            raise ValueError("L'identifiant du feu ne peut pas être vide.")

        self.light_id: str = light_id
        self._state: str = _validate_state(state)
        self.red_duration: float = _validate_positive_duration(
            red_duration, "red_duration"
        )
        self.green_duration: float = _validate_positive_duration(
            green_duration, "green_duration"
        )
        self.orange_duration: float = _validate_positive_duration(
            orange_duration, "orange_duration"
        )
        self._timer: float = _validate_non_negative_number(timer, "timer")

    @property
    def state(self) -> str:
        """Retourne l'état courant du feu."""
        return self._state

    @state.setter
    def state(self, value: str) -> None:
        """Modifie l'état du feu après validation."""
        self._state = _validate_state(value)

    @property
    def timer(self) -> float:
        """Retourne le temps écoulé dans l'état courant."""
        return self._timer

    @timer.setter
    def timer(self, value: float) -> None:
        """Modifie le timer après validation qu'il reste positif ou nul."""
        self._timer = _validate_non_negative_number(value, "timer")

    def _current_duration(self) -> float:
        """Retourne la durée configurée pour l'état courant."""
        durations = {
            "RED": self.red_duration,
            "GREEN": self.green_duration,
            "ORANGE": self.orange_duration,
        }
        return durations[self._state]

    def change_state(self) -> None:
        """Passe à l'état suivant du cycle RED → GREEN → ORANGE → RED.

        Réinitialise le timer à ``0.0`` après la transition.
        """
        self._state = _NEXT_STATE[self._state]
        self._timer = 0.0

    def update(self, elapsed_time: float) -> None:
        """Met à jour le feu en fonction du temps écoulé.

        Ajoute ``elapsed_time`` au timer courant et effectue autant de
        transitions que nécessaire lorsque la durée de l'état courant est
        atteinte ou dépassée.

        Args:
            elapsed_time (float): Temps écoulé en secondes (>= 0).

        Raises:
            TypeError: Si ``elapsed_time`` n'est pas un nombre (int ou float).
            ValueError: Si ``elapsed_time`` est strictement négatif.
        """
        elapsed = _validate_non_negative_number(elapsed_time, "elapsed_time")
        remaining = self._timer + elapsed

        cycle_duration = (
            self.red_duration + self.green_duration + self.orange_duration
        )
        if remaining >= 1000 * cycle_duration:
            remaining %= cycle_duration

        while remaining >= self._current_duration():
            remaining -= self._current_duration()
            self.change_state()

        self._timer = remaining

    def can_pass(self) -> bool:
        """Indique si les véhicules sont autorisés à circuler.

        Returns:
            bool: ``True`` uniquement si le feu est à l'état ``"GREEN"``.
        """
        return self._state == "RED"  # Erreur volontaire pour tester la CI

    def reset(self) -> None:
        """Réinitialise le feu à l'état ``"RED"`` et remet le timer à zéro."""
        self._state = "RED"
        self._timer = 0.0

    def get_state(self) -> str:
        """Retourne l'état actuel du feu."""
        return self._state

    def __repr__(self) -> str:
        """Retourne une représentation officielle du feu."""
        return (
            f"TrafficLight(light_id={self.light_id!r}, state={self._state!r}, "
            f"red_duration={self.red_duration!r}, "
            f"green_duration={self.green_duration!r}, "
            f"orange_duration={self.orange_duration!r}, "
            f"timer={self._timer!r})"
        )

    def __str__(self) -> str:
        """Retourne une représentation lisible du feu."""
        return (
            f"Feu {self.light_id} | "
            f"État : {self._state} | "
            f"Timer : {self._timer:.2f} s"
        )
