
import folium
from pathlib import Path


def afficher_carte(reseau, fichier="out/carte_reseau.html"):
    """Affiche un réseau routier fictif sur une carte interactive."""

    # Coordonnées fictives : latitude, longitude
    intersections = {
        "I1": (36.800, 10.180),
        "I2": (36.810, 10.200),
        "I3": (36.800, 10.220),
    }

    # Géométrie fictive des routes
    geometries = {
        "A1": [
            (36.795, 10.165),
            intersections["I1"],
            (36.812, 10.190),
            intersections["I2"],
            (36.812, 10.212),
            intersections["I3"],
            (36.795, 10.235),
        ],
        "B1": [
            (36.825, 10.175),
            intersections["I1"],
            (36.790, 10.192),
            intersections["I2"],
            (36.790, 10.210),
            intersections["I3"],
            (36.825, 10.230),
        ],
    }

    couleurs = {
        "A1": "#1976D2",
        "B1": "#2E7D32",
    }

    # Carte centrée sur le réseau fictif
    carte = folium.Map(
        location=[36.807, 10.200],
        zoom_start=14,
        tiles="CartoDB positron"
    )

    # Dessiner les routes
    for route in reseau.routes:
        points = geometries.get(route.nom)

        if points is None:
            continue

        folium.PolyLine(
            points,
            color=couleurs.get(route.nom, "#616161"),
            weight=7,
            opacity=0.9,
            tooltip=(
                f"Route {route.nom} | "
                f"{route.longueur} km | "
                f"Limite : {route.limite_vitesse} km/h"
            )
        ).add_to(carte)

        # Position approximative du véhicule sur la géométrie
        for vehicule in route.vehicules:
            ratio = min(
                max(vehicule.position / route.longueur, 0),
                1
            )

            segment = ratio * (len(points) - 1)
            index = min(int(segment), len(points) - 2)
            fraction = segment - index

            lat1, lon1 = points[index]
            lat2, lon2 = points[index + 1]

            latitude = lat1 + fraction * (lat2 - lat1)
            longitude = lon1 + fraction * (lon2 - lon1)

            folium.CircleMarker(
                location=[latitude, longitude],
                radius=7,
                color="white",
                weight=2,
                fill=True,
                fill_color="#E53935",
                fill_opacity=1,
                tooltip=f"{vehicule.identifiant} — {route.nom}",
                popup=(
                    f"<b>Véhicule {vehicule.identifiant}</b><br>"
                    f"Route : {route.nom}<br>"
                    f"Position : {vehicule.position:.2f} km<br>"
                    f"Vitesse : {vehicule.vitesse:.2f} km/h"
                )
            ).add_to(carte)

    # Dessiner les intersections
    for nom, coord in intersections.items():
        intersection = next(
            (i for i in reseau.intersections if i.nom == nom),
            None
        )

        if intersection is None:
            continue

        folium.Marker(
            location=coord,
            tooltip=nom,
            popup=(
                f"<b>Intersection {nom}</b><br>"
                f"Routes : {', '.join(intersection.routes)}"
            ),
            icon=folium.Icon(
                color="darkblue",
                icon="random",
                prefix="fa"
            )
        ).add_to(carte)

    # Légende
    legende = """
    <div style="
        position: fixed;
        bottom: 30px;
        left: 30px;
        z-index: 9999;
        background: white;
        padding: 12px;
        border: 1px solid #bbb;
        border-radius: 8px;
        font-size: 14px;">
        <b>Réseau routier fictif</b><br>
        <span style="color:#1976D2;">━━</span> Route A1<br>
        <span style="color:#2E7D32;">━━</span> Route B1<br>
        <span style="color:#E53935;">●</span> Véhicule<br>
        <span style="color:#1565C0;">●</span> Intersection
    </div>
    """

    carte.get_root().html.add_child(folium.Element(legende))

    chemin = Path(fichier)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    carte.save(str(chemin))

    print(f"Carte générée : {chemin.resolve()}")
    return str(chemin)
