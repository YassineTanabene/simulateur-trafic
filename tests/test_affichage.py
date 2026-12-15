
import matplotlib.pyplot as plt
from out.affichage import afficher_positions


def historique_test():
    return [
        {
            "tour": 1,
            "vehicules": [
                {"identifiant": "V001", "position": 2.0},
                {"identifiant": "V002", "position": 5.0}
            ]
        },
        {
            "tour": 2,
            "vehicules": [
                {"identifiant": "V001", "position": 4.0},
                {"identifiant": "V002", "position": 7.0}
            ]
        }
    ]


def test_afficher_positions_historique_vide(capsys):
    afficher_positions([])

    captured = capsys.readouterr()
    assert "Aucune donnée à afficher." in captured.out


def test_afficher_positions_graphique(monkeypatch):
    appels_plot = []
    appels_show = []

    monkeypatch.setattr(
        plt,
        "plot",
        lambda *args, **kwargs: appels_plot.append((args, kwargs))
    )

    monkeypatch.setattr(
        plt,
        "show",
        lambda: appels_show.append(True)
    )

    afficher_positions(historique_test())

    assert len(appels_plot) == 2
    assert len(appels_show) == 1


def test_afficher_positions_un_seul_vehicule(monkeypatch):
    appels_plot = []

    monkeypatch.setattr(
        plt,
        "plot",
        lambda *args, **kwargs: appels_plot.append((args, kwargs))
    )

    monkeypatch.setattr(plt, "show", lambda: None)

    historique = [
        {
            "tour": 1,
            "vehicules": [
                {"identifiant": "V001", "position": 3.0}
            ]
        }
    ]

    afficher_positions(historique)

    assert len(appels_plot) == 1
    assert appels_plot[0][1]["label"] == "V001"
