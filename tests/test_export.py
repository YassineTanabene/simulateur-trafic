
import json
import csv
from out.export import exporter_json, exporter_csv


def historique_test():
    return [
        {
            "tour": 1,
            "vehicules": [
                {
                    "identifiant": "V001",
                    "position": 2.5,
                    "vitesse": 60,
                    "route": "R1"
                },
                {
                    "identifiant": "V002",
                    "position": 4.0,
                    "vitesse": 80,
                    "route": "R2"
                }
            ]
        },
        {
            "tour": 2,
            "vehicules": [
                {
                    "identifiant": "V001",
                    "position": 3.5,
                    "vitesse": 60,
                    "route": "R1"
                }
            ]
        }
    ]


def test_exporter_json(tmp_path):
    fichier = tmp_path / "resultats.json"
    historique = historique_test()

    exporter_json(historique, fichier)

    assert fichier.exists()

    with fichier.open(encoding="utf-8") as f:
        contenu = json.load(f)

    assert contenu == historique


def test_exporter_json_cree_dossier(tmp_path):
    fichier = tmp_path / "nouveau_dossier" / "resultats.json"

    exporter_json(historique_test(), fichier)

    assert fichier.exists()


def test_exporter_csv(tmp_path):
    fichier = tmp_path / "resultats.csv"
    historique = historique_test()

    exporter_csv(historique, fichier)

    assert fichier.exists()

    with fichier.open(encoding="utf-8", newline="") as f:
        lignes = list(csv.DictReader(f))

    assert len(lignes) == 3
    assert lignes[0]["tour"] == "1"
    assert lignes[0]["identifiant"] == "V001"
    assert lignes[0]["route"] == "R1"
    assert lignes[2]["tour"] == "2"


def test_exporter_csv_cree_dossier(tmp_path):
    fichier = tmp_path / "nouveau_dossier" / "resultats.csv"

    exporter_csv(historique_test(), fichier)

    assert fichier.exists()


def test_exporter_csv_historique_vide(tmp_path):
    fichier = tmp_path / "vide.csv"

    exporter_csv([], fichier)

    assert fichier.exists()

    with fichier.open(encoding="utf-8", newline="") as f:
        lignes = list(csv.DictReader(f))

    assert lignes == []
