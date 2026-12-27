# Virage

Billetterie de football de démonstration, en vraie 3D temps réel. On part de l'espace, on plonge vers la ville, on remonte l'esplanade jusqu'au stade, on touche une tribune, on touche un siège, on voit le match depuis cette place, on reçoit son billet 3D.

Match, équipes, prix et places libres sont inventés. Rien n'est vendu.

## Lancer

```
python3 -m http.server 8000
```

Puis ouvrir http://localhost:8000. Aucune compilation.

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `js/app.js` | Le parcours : caméra, choix des places, commande |
| `js/geste.js` | Le toucher : défilement sur la glace, ressort qui suit le doigt |
| `js/monde.js` | Moteur de rendu : lumière, éblouissement, couleurs, image finale |
| `js/cuvette.js` | Le stade : tribunes, toit, pelouse, écran géant, sièges |
| `js/foule.js` | Le public, une personne par place prise |
| `js/terre.js` | La Terre vue de l'espace, le lever de soleil |
| `js/ville.js` | Le ciel, les nuages, le parvis |
| `js/quartier.js` | La ville : rues, îlots, tours, squares, réverbères |
| `js/esplanade.js` | L'esplanade : bassin miroir, jets d'eau, passants, voitures |
| `js/match.js`, `js/acteurs.js` | Le match, le penalty, les joueurs et les voisins de tribune |
| `js/fete.js` | Tifo, drapeaux, fumigènes, confettis |
| `js/son.js` | Le son, fabriqué en direct : vent, foule, tambour, clameur |
| `js/billet.js` | Les billets 3D |
| `js/stade.js` | Le plan des places, les prix, les distances |
| `atelier/` | Scripts Python qui ont fabriqué les modèles et les matières |

## Licences

Tout est dans `licences.txt`. Personnages : Microsoft Rocketbox (MIT). Voiture : Car Concept (CC-BY 4.0). Matières : [Poly Haven](https://polyhaven.com) et [ambientCG](https://ambientcg.com) (CC0). Cartes de la Terre : Solar System Scope (CC-BY 4.0). Moteur : three.js (MIT). Polices : Archivo et Inter (OFL).

Un site par [lamaisonvitrine.fr](https://lamaisonvitrine.fr).
