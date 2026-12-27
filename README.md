# Virage

Billetterie de football de démonstration, en vraie 3D temps réel. On déchire un billet, on plonge vers le stade, on touche une tribune, on touche un siège, on voit le match depuis cette place, on reçoit son billet 3D.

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
| `js/ville.js` | Le ciel, les nuages, la ville de nuit |
| `js/match.js`, `js/fete.js` | Le match, le penalty, les confettis |
| `js/billet.js` | Les billets 3D |
| `js/stade.js` | Le plan des places, les prix, les distances |
| `atelier/` | Scripts Python qui ont fabriqué les modèles et les matières |

## Licences

Matières : [Poly Haven](https://polyhaven.com) et [ambientCG](https://ambientcg.com), CC0. Moteur : three.js, MIT (`lib/three-LICENSE.txt`). Police : Archivo, OFL (`fonts/OFL.txt`).
