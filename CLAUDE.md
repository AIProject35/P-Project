# Le cap (à relire avant chaque étape)

**But : une billetterie de football en vraie 3D temps réel, au niveau du short « 3D Basketball Ticket Website » (PARQUET).** Rendu ultra pro, réaliste. Si une décision éloigne de ça, elle est mauvaise.

## Ce que le short fait, et qu'il faut égaler
1. Un billet 3D sur fond sombre, qu'on déchire.
2. Une plongée depuis le ciel : altitude qui descend, nuages, traînées de lumière, ville de nuit, stade qui brille.
3. Le toit s'ouvre, on voit toute la cuvette. « Choisis ta vue » : les tribunes se touchent directement en 3D, une étiquette donne le bloc.
4. La caméra vole jusqu'au bloc : vrais sièges 3D, les gens = places prises, les sièges vides = places libres. **On touche un siège en 3D.**
5. On est assis à cette place exacte : foule devant soi, écran géant, match en cours, le public explose sur l'action.
6. Le billet final en 3D : bloc, rang, siège, vue depuis la place, prix, commande.

## Règles
- **Se noter sur 10 dans `FICHE.md`, à chaque tour, sur de vraies images. Sous 8,5 dans une catégorie ou en note générale : on retravaille.**
- La 3D est en direct (WebGL) : jamais une grille 2D ou une image fixe à la place d'un moment clé.
- Une vraie raison d'exister : choisir sa place et prendre son billet.
- Droit au but : textes très courts, en français simple.
- Rien de faux présenté comme vrai : match, prix et places libres sont signalés comme fictifs ; distances calculées ; lois du jeu exactes (but 7,32 × 2,44 m, penalty 11 m).
- Original : notre sport, nos couleurs (rouge, blanc, vert pelouse), notre stade. On s'inspire du niveau et du déroulé, on ne copie pas le graphisme.
- D'abord le téléphone (iPhone), puis l'ordinateur. Fluide : peu d'appels de dessin, résolution qui s'adapte.
- Matières réelles : Poly Haven et ambientCG (CC0).
- À la fin, si le site est bon : en faire un skill réutilisable.

## Signature
« Un site par lamaisonvitrine.fr » (lien vers https://lamaisonvitrine.fr) : visible, discrète, à l'ouverture et dans la fenêtre d'infos. Demande du client, à garder.

## Retour du client sur la première version (à ne jamais oublier)
« Pas réaliste, pas organisé, l'inspection du billet au début ne sert à rien, les billets ne sont pas beaux, ultra plat, aucune émotion, pas le ressenti du short. »
- **Ouvrir sur le vertige**, pas sur un billet : la Terre de nuit vue de l'espace, le soleil, puis la chute.
- **Une seule action par écran**, un seul fil : le billet en bas de l'écran, qui se remplit (bloc, rang, siège, prix).
- **Contraste** : vrai noir, blanc de projecteur, rouge de fumigène, vert de pelouse. Jamais de voile marron.
- **Des gens crédibles** : cheveux, vêtements ; tout près, des silhouettes à contre-jour au contour lumineux.
- **L'émotion du foot** : monter l'escalier et découvrir la pelouse, le tifo, les fumigènes, la clameur. Avec du son.
- **Le billet est un bel objet imprimé**, il arrive à la fin comme une récompense.
- Le billet suit le doigt et la souris ; le défilement glisse comme sur la glace (déjà fait, à garder).
- **De vrais personnages avec de vraies textures** (peau, visage, vêtements photographiés) : « il n'y a rien de réaliste, c'est horrible ». Jamais de mannequins ni de couleurs plates.
- **Chacun sa tête** : visages, coiffures, corpulences, vêtements différents.
- **Pas d'allée ni de couloir d'immeubles** : « stupide, pas bien organisé, pas beau ». Devant le stade, une grande esplanade ouverte avec un bassin miroir. Autour, une vraie ville bien rangée : rues droites, îlots alignés à cour intérieure, immeubles du même style, squares plantés.
- **La ville vit** : des voitures qui roulent vraiment (phares, feux rouges), visibles pendant la descente et à l'arrivée.
- **De vraies couleurs, de vrais effets de lumière (shaders)** : couleurs franches et profondes, reflets, halos de projecteurs, contre-jours, brume traversée par la lumière. Rien de terne.
- **Interface style Apple, parfaite et responsive** : police système (SF sur iPhone), verre dépoli flottant, feuille en bas de l'écran, grandes marges, coins concentriques, ressorts, cibles d'au moins 44 px, zones sûres de l'iPhone. Jamais de logo ni de marque Apple. À contrôler à 320, 360, 390, 430 px, en paysage, sur tablette et sur ordinateur.

## Direction artistique (« il faut que ça donne envie », tout doit être pensé)
- **Le rouge se mérite** : stade blanc nacré, nuit bleu-noir (#05070d), pelouse émeraude. Le rouge (#e0261a) = « toi » (ton siège, ton billet) et le but : la façade et tout le stade passent au rouge.
- **Blanc = libre, rouge = ta place.** Bouton principal blanc, texte noir.
- **Typographie** : les mots en police système (SF), les chiffres et « But ! » en Archivo très étroit, très gras, très grand (la voix du stade : panneaux, maillots, billet).
- **Placement** : jamais de texte posé sur la foule. Titre, info et bouton dans une seule feuille de verre, centrés ; l'image reste libre.
- **La feuille est le billet** : bloc, rang, siège, total se remplissent ; toucher une case y ramène.

## Les 12 mots du réalisme (short « Say these 12 words to Claude », @ExpertDev1) : tous obligatoires
Source : commentaire et sous-titres vus sur la capture du client. À cocher un par un, avec une image avant / après pour chacun.
1. **Textures** : de vraies photos partout (peau, tissu, béton, herbe, bitume), jamais d'aplat.
2. **Normal map** : le relief dans la matière (plis, grain du béton, brins d'herbe, mailles).
3. **Roughness** : chaque matière brille à sa façon (peau, plastique des sièges, métal, sol mouillé).
4. **Golden hour sun** : une lumière principale chaude et rasante. Chez nous : lever de soleil sur la Terre à l'ouverture, puis les projecteurs du stade.
5. **Soft shadows** : ombres douces sous les gens, les joueurs, les voitures, le toit.
6. **Ambient occlusion** : le noir dans les creux (entre les sièges, sous les gradins, sous les bras).
7. **Subsurface scattering** : la lumière traverse (oreilles et doigts à contre-jour, drapeaux et tifo éclairés par derrière). « Sun glows through the paper flags. »
8. **Reflections** : « puddles become mirrors » : rues mouillées, flaques, pelouse arrosée, carrosseries.
9. **Fog** : brume de profondeur, faisceaux visibles, fumigènes.
10. **Bloom** : halo autour des lampes, des phares, de l'écran.
11. **Motion blur** : flou de vitesse pendant la chute, sur les voitures et le ballon.
12. **ACES** : couleurs de cinéma, noirs profonds, blancs qui ne brûlent pas.
