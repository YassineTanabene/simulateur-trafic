
class SimulationError(Exception):
    """Erreur générale du simulateur."""


class ConfigurationError(SimulationError):
    """Erreur liée à la configuration du réseau."""


class RouteError(SimulationError):
    """Erreur liée aux routes."""
