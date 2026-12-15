
import csv
import json
from pathlib import Path


def exporter_json(historique, fichier="out/resultats.json"):
    chemin = Path(fichier)
    chemin.parent.mkdir(parents=True, exist_ok=True)

    with chemin.open("w", encoding="utf-8") as f:
        json.dump(historique, f, ensure_ascii=False, indent=4)

    print(f"Résultats JSON exportés vers : {chemin}")


def exporter_csv(historique, fichier="out/resultats.csv"):
    chemin = Path(fichier)
    chemin.parent.mkdir(parents=True, exist_ok=True)

    with chemin.open("w", newline="", encoding="utf-8") as f:
        champs = ["tour", "identifiant", "position", "vitesse", "route"]
        writer = csv.DictWriter(f, fieldnames=champs)
        writer.writeheader()

        for etat in historique:
            for vehicule in etat["vehicules"]:
                writer.writerow({
                    "tour": etat["tour"],
                    **vehicule
                })

    print(f"Résultats CSV exportés vers : {chemin}")
