
import pytest
from main import charger_reseau


def test_fichier_config_introuvable():
    with pytest.raises(FileNotFoundError):
        charger_reseau("fichier_inexistant.json")


def test_json_invalide(tmp_path):
    fichier = tmp_path / "config.json"
    fichier.write_text("{ JSON invalide", encoding="utf-8")

    with pytest.raises(ValueError):
        charger_reseau(fichier)


def test_configuration_routes_manquantes(tmp_path):
    fichier = tmp_path / "config.json"
    fichier.write_text('{"vehicules": []}', encoding="utf-8")

    with pytest.raises(ValueError):
        charger_reseau(fichier)


def test_vehicule_sur_route_inexistante(tmp_path):
    fichier = tmp_path / "config.json"
    fichier.write_text(
        '{"routes": [], "vehicules": [{"identifiant": "V1", '
        '"position": 0, "vitesse": 30, "route": "INCONNUE"}]}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Route inconnue pour le véhicule"):
        charger_reseau(fichier)
