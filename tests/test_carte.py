
from types import SimpleNamespace
from pathlib import Path
from out.carte import afficher_carte


def creer_reseau_test():
    vehicule = SimpleNamespace(
        identifiant="V001",
        position=5.0,
        vitesse=60.0
    )

    route = SimpleNamespace(
        nom="A1",
        longueur=10.0,
        limite_vitesse=90,
        vehicules=[vehicule]
    )

    intersection = SimpleNamespace(
        nom="I1",
        routes=["A1", "B1"]
    )

    return SimpleNamespace(
        routes=[route],
        intersections=[intersection]
    )


def test_afficher_carte_genere_html(tmp_path):
    reseau = creer_reseau_test()
    fichier = tmp_path / "carte.html"

    resultat = afficher_carte(reseau, fichier)

    assert Path(resultat).exists()
    assert resultat == str(fichier)


def test_afficher_carte_contient_vehicule_et_route(tmp_path):
    reseau = creer_reseau_test()
    fichier = tmp_path / "carte.html"

    afficher_carte(reseau, fichier)

    contenu = fichier.read_text(encoding="utf-8")

    assert "V001" in contenu
    assert "A1" in contenu
    assert "Réseau routier fictif" in contenu


def test_afficher_carte_route_inconnue(tmp_path):
    route = SimpleNamespace(
        nom="R99",
        longueur=10,
        limite_vitesse=50,
        vehicules=[]
    )

    reseau = SimpleNamespace(
        routes=[route],
        intersections=[]
    )

    fichier = tmp_path / "carte.html"

    resultat = afficher_carte(reseau, fichier)

    assert Path(resultat).exists()


def test_afficher_carte_intersection_inexistante(tmp_path):
    reseau = SimpleNamespace(
        routes=[],
        intersections=[]
    )

    fichier = tmp_path / "carte.html"

    resultat = afficher_carte(reseau, fichier)

    assert Path(resultat).exists()


def test_afficher_carte_cree_dossier(tmp_path):
    reseau = creer_reseau_test()
    fichier = tmp_path / "nouveau_dossier" / "carte.html"

    afficher_carte(reseau, fichier)

    assert fichier.exists()
