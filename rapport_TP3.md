# Compte rendu TP3 — Tests avancés, couverture et optimisation

**Projet :** `simulateur_trafic`  
**Date d’exécution :** 6 novembre 2026  
**Environnement :** Python 3.14.3, pytest 9.2.0, Windows

## Objectif

Renforcer les tests du simulateur, vérifier les exceptions et la couverture, puis mesurer une simulation de 1 000 tours avant d’évaluer les possibilités d’optimisation. Les résultats ci-dessous proviennent des commandes exécutées dans le virtualenv du projet.

## 1. Fixtures et tests paramétrés

`tests/conftest.py` fournit `route_valide` et `vehicule_valide`. Les tests `test_creation_route` et `test_ajouter_vehicule` utilisent la première fixture ; `test_ajouter_vehicule` et `test_avancer_delta_t_negatif` utilisent la seconde. La création de route est paramétrée sur cinq cas explicites : deux routes normales, une longueur limite valide et deux paramètres invalides (longueur nulle et limite de vitesse nulle). Les cas valides vérifient les attributs ; les cas invalides attendent `ValueError`.

La suite complète a terminé avec **137 tests réussis, 0 échec**. Le premier lancement a rencontré un blocage du dossier temporaire Windows dans le sandbox ; il a été relancé avec `--basetemp=.pytest-tmp-tp3` dans le projet. Deux avertissements Matplotlib sur la légende vide et cinq avertissements Folium concernant les tuiles CartoDB ont persisté.

## 2. Exceptions et couverture

Le chargeur `charger_reseau()` traite les cas de configuration : `FileNotFoundError` si le fichier manque, `ValueError` pour un JSON invalide, une clé obligatoire manquante ou un véhicule affecté à une route inconnue. Le test `test_vehicule_sur_route_inexistante` a été ajouté pour vérifier explicitement ce dernier cas. Les validations de vitesse négative et de longueur nulle lèvent `ValueError`. L’analyseur retourne `0.0` quand le réseau ne contient aucun véhicule, évitant une division par zéro.

Les exceptions personnalisées `SimulationError`, `ConfigurationError` et `RouteError` sont définies mais ne sont pas utilisées par le code fonctionnel. Le rapport ne prétend donc pas qu’elles interviennent à l’exécution.

Couverture mesurée avec `pytest-cov` sur `core`, `models`, `out` et `exceptions` : **84 % (172/204 instructions)**, avec **32 instructions non exécutées**. Principales lignes manquantes : `core/analyseur.py` lignes 34 et 40–56 ; `models/reseau.py` lignes 6–8, 11, 31–32 et 46 ; `models/vehicule.py` lignes 21–29 ; `models/route.py` lignes 5, 8 et 22. Le module des exceptions personnalisées est à 0 %, car ces classes ne sont jamais levées. Le rapport HTML a été généré sous `htmlcov_tp3/`.

## 3. Profilage et optimisation

`profilage.py` a été exécuté avec `cProfile` sur **1 000 tours** et `afficher=False`. Le profil sauvegardé dans `profilage.prof` contient **14 104 appels** pour environ **0,007 s**. Les coûts cumulés les plus élevés concernent `Simulateur.lancer_simulation` (0,006 s), `ReseauRoutier.simuler_trafic` (0,005 s), `Route.mettre_a_jour_vehicules` (0,004 s) et `Vehicule.avancer` (0,003 s). Ces valeurs sont très courtes et varient avec la machine ; elles identifient les boucles de déplacement comme zone de travail, sans justifier à elles seules une optimisation.

Aucun résultat avant/après fiable n’est disponible et aucune optimisation n’a été appliquée. Cython et Numba ne sont pas installés. Le noyau étudié est léger (5 véhicules et quelques opérations Python par tour) : compiler ou accélérer une telle charge n’aurait pas produit une comparaison pertinente dans ce TP. SnakeViz est présent dans l’environnement, mais son graphique n’a pas été contrôlé : le navigateur a refusé l’ouverture d’un fichier local (`file:`) selon sa politique d’URL. Je n’ai pas contourné cette restriction.

## 4. Exécution fonctionnelle

Le programme principal a été exécuté sur `data/config_reseau.json` : **2 routes**, **3 intersections**, **5 véhicules**, **10 tours**. Les statistiques finales affichent une vitesse moyenne de **40,00 km/h**, aucun encombrement détecté, et des temps estimés de **6,67 min** pour A1 et **12,86 min** pour B1. Les exports CSV et JSON ainsi qu’une carte HTML ont été générés dans `out/tp3_resultats.csv`, `out/tp3_resultats.json` et `out/tp3_carte_reseau.html`. Le graphique authentique de l’exécution est fourni ci-dessous.

![Évolution de la position des véhicules issue de l’exécution du programme](captures_rapport/positions_simulation.png)

*Figure 1 — Positions des cinq véhicules au fil des dix tours (sortie Matplotlib du programme principal).*

La carte HTML et le rapport de couverture HTML sont présents sur disque. Leur contenu et le rapport de couverture terminal ont été vérifiés ; l’ouverture et la capture dans un navigateur n’ont pas pu être effectuées en raison du refus de la politique URL pour les fichiers locaux.

## Conclusion

Les fixtures, les cinq cas paramétrés et les cas d’exception demandés sont couverts. La suite complète passe (**137/137**) et la couverture mesurée est de **84 %**. Le profil `cProfile` a été produit et les principales fonctions coûteuses identifiées. Aucune optimisation Cython/Numba n’est revendiquée ; les mesures sont trop courtes pour démontrer un gain. Les limites restantes sont les lignes non couvertes, les classes d’exceptions personnalisées inutilisées et l’inspection visuelle du HTML/SnakeViz bloquée par la politique du navigateur.
