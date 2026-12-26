# Passation : Musée des souvenirs

À lire en entier avant de toucher au code. Le projet a été développé jusqu'ici avec Claude ; ce fichier contient tout ce qu'il faut pour le reprendre.

## Le projet

Un disque dur de photos et de vidéos (environ 60 000 fichiers, rangés en dossiers et sous-dossiers) devient un musée 3D qu'on visite dans le navigateur. Le livrable est **un seul fichier HTML**, hors ligne, sans installation, ouvert par quelqu'un qui n'est pas informaticien, sur un PC Linux.

Le propriétaire du projet parle français : lui répondre en français, court. L'interface est en français aussi.

## Ce qu'il a demandé, et qui reste valable

- Des salles aux styles très variés, pas « une vieille maison partout ». Chaque étage doit être spectaculaire : modèles, effets, façon de présenter les fichiers.
- De **grandes** photos avec des cadres **fins**. Les petits tableaux ont été refusés.
- Rien de moche, rien de générique.
- Aucun clipping au seuil des portes.
- Des ascenseurs pour aller directement à un dossier éloigné.
- Le fonctionnement avec 60 000 fichiers.
- Sa méthode : audit, correction, jugement critique, puis on recommence.
- Lui envoyer les fichiers directement, jamais dans un zip.

## État actuel (v6.1, 26 décembre 2026)

- 12 mondes. Halls : `rotonde`, `nuages`. Galeries : `palais`, `patio`, `bambou`, `tokyo`, `metro`, `ocean`, `glace`, `orbite`, `maison`, `cinema`. Aperçu : `dist/Les 12 mondes.jpg`.
- **Confirmé par l'utilisateur :** ça marche sur le PC Linux avec Firefox (version 6.0).
- **Pas encore confirmé :** la correction 6.1 pour Chromium sous Linux (voir « Ouverture des dossiers »).
- Aucune tâche en cours, aucun bug connu bloquant.

### Limites connues

- Les tests ont tourné sans carte graphique (rendu logiciel). La fluidité sur un vrai GPU n'a jamais été mesurée ici.
- `palais` : dans `tests/marche.py`, la marche automatique tout droit s'arrête à côté de la porte du fond (x = 1,5), parce qu'elle contourne les banquettes. En visant la porte, on sort (`tests/parcours.py`).
- Les formats que le navigateur ne lit pas (HEIC et TIFF le plus souvent, AVI, MKV, MTS…) affichent un cadre de remplacement. Une conversion n'existe pas.
- Il n'y a pas de sauvegarde du dossier choisi : il faut le rouvrir à chaque visite.

### Idées possibles, non demandées

Lecture des HEIC, mémoire du dernier dossier, visite guidée automatique, recherche par date.

## Démarrer

```bash
npm install
npm run build                      # dist/Musee des souvenirs.html (environ 21 Mo)
npm run dev                        # pareil, sans minification
```

**Blender n'est pas nécessaire** pour modifier le code, l'interface, les effets ou les photos : les mondes déjà cuits sont dans `out/`. Il ne sert qu'à changer l'architecture ou l'éclairage d'un monde.

Ne jamais modifier `dist/` à la main : tout vient de `src/` et `out/`.

## Organisation

| Chemin | Rôle |
| --- | --- |
| `src/core.js` | Lecture des dossiers, arborescence, découpage en salles, dates EXIF, choix du monde de chaque dossier |
| `src/engine.js` | Three.js : rendu, chargement des mondes, lightmaps, sols miroirs, reflets, qualité |
| `src/rooms.js` | Construction d'une salle, chargement des photos, cadres, portes, ascenseur |
| `src/worlds.js` | Les 12 mondes : ambiance, effets, objets animés |
| `src/sound.js` | Sons et ambiances, synthétisés |
| `src/app.js` | Boucle, déplacements, collisions, interface, ouverture d'un dossier |
| `src/index.html` | Page, styles, textes |
| `build.mjs` | Regroupe code, polices et `out/` dans un seul HTML |
| `bl/` | Scènes Blender : `kit.py` (outils et cuisson), `mats.py` (matériaux), `worlds.py` (les 12 mondes) |
| `tools/` | `fetch.py` (assets), `bake.sh` (cuisson), `pack.py` (textures), `pv.py` (aperçus des portes), `demo.py` (photos de démo), `sky.py` (ciels) |
| `out/w`, `t`, `x`, `pv`, `demo` | Résultats cuits, versionnés, embarqués dans le HTML |
| `tests/` | Tests Playwright |

## Comment ça marche

**Dossiers vers salles** (`core.js`). Un dossier qui a des sous-dossiers est un hall, sinon c'est une galerie. Au-delà de 40 fichiers (`BIG`), un dossier est découpé en salles de 20 (`CHUNK`), regroupées par 10 (`GROUP`). Un hall a 10 portes au plus (`DOORS`), puis une porte « Suite ». `assignWorlds` choisit le monde : d'abord des mots du nom (« Japon » donne Tokyo, « Noël » la maison), sinon un tirage stable sans répétition proche. Une majorité de vidéos donne le cinéma.

**Un monde.** Une galerie est faite de trois modules : `S` (entrée), `B` (travée répétée n fois), `N` (fond). Un hall est un seul module `H`. Chaque module porte des *ancres* (`photo`, `door`, `lift`, `texte`…) placées dans Blender et lues par `buildRoom`. Les obstacles en viennent aussi.

**Lumière.** Cuite avec Cycles : lightmaps (`*_B.webp`, etc.) pour l'architecture, couleurs de sommets pour les objets. Les sols réfléchissants, les reflets, le bloom et l'étalonnage sont calculés en direct.

**Repères.** Blender est en Z vers le haut, Three.js en Y vers le haut. On avance vers les Z négatifs dans une galerie.

**Performance.** Photos chargées par file d'attente selon la distance, salle précédente libérée à chaque porte, qualité HD, SD ou ÉCO qui baisse seule si ça rame. Ne jamais charger toutes les photos d'un coup.

## Ouverture des dossiers : à ne pas casser

Le gros bouton utilise **`<input webkitdirectory>`**, volontairement. `showDirectoryPicker` refuse sous Linux tout ce qui est sous `/run`, où sont souvent montés les disques externes (« contient des fichiers système »), ainsi que le dossier personnel lui-même. Il ne sert que de secours, derrière « Essayer une autre méthode ». Le glisser-déposer marche aussi.

- Un sous-dossier illisible est sauté, il ne doit jamais faire échouer l'ouverture.
- Les messages d'erreur doivent donner la vraie cause (droits, dossier vide, 3D indisponible).
- Si Chromium est installé en snap, il faut une fois : `sudo snap connect chromium:removable-media`.
- L'origine exacte du message « Impossible de lire ce dossier » vu en 6.0 avec des images locales n'a pas été confirmée. L'hypothèse principale est un seul élément illisible qui arrêtait toute la lecture.

## Refaire un monde (Blender)

```bash
python3.11 -m venv venv && venv/bin/pip install -r requirements.txt   # bpy 4.2.0 exige Python 3.11
venv/bin/python tools/fetch.py        # environ 670 Mo depuis Poly Haven, non versionnés
bash tools/bake.sh tokyo              # long sans GPU
venv/bin/python tools/pack.py
npm run build
venv/bin/python tools/pv.py tokyo     # aperçu vu à travers les portes
npm run build
```

- `worlds.py` plante parfois en quittant, après avoir écrit « OK » : le résultat est bon quand même.
- `deco`, `glace`, `metrotile` et `persan` sont des textures maison, absentes de Poly Haven : elles sont dans `assets/tex` et n'ont pas de script pour les refaire.
- `out/x/earth*`, `eclouds` et `leaf` ont été faits à la main, sans script non plus. Ne pas les supprimer.
- `demo.py` et `sky.py` servent rarement : leurs résultats sont déjà dans `out/`.

## Tester

Il faut Chrome (chemin réglable avec la variable `CHROME`), `pip install playwright pillow`, et un build à jour.

```bash
python3 tests/faux_disques.py         # crée /tmp/petits et /tmp/gros (60 000 fichiers)
python3 tests/ouverture.py            # bouton, refus du navigateur, dossier interdit, sans WebGL
python3 tests/parcours.py             # portes, ascenseur, recherche, visionneuse
python3 tests/gros_dossier.py         # 60 000 fichiers, puis mobile
python3 tests/marche.py               # traversée des 10 galeries
python3 tests/vues.py "tokyo:0,6,0,3" # capture dans out/ : x, distance, angle, inclinaison
```

`window.__m` expose l'état du musée pour les tests. `window.__stop = true` arrête la boucle de rendu, utile sans GPU.

Après un changement visuel, **regarder les captures**, pas seulement l'absence d'erreur.

## Vie privée

Dépôt public : ne jamais y mettre de vraies photos de famille, ni de noms de dossiers réels. Les photos de démo viennent toutes de panoramas libres.
