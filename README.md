# Musée des souvenirs

Un musée 3D qui s'ouvre dans le navigateur, à partir d'un dossier de photos et de vidéos. Chaque dossier devient une salle, reliée aux autres par des portes et un ascenseur. Tout reste sur l'ordinateur, rien n'est envoyé.

**Pour l'utiliser :** télécharger `dist/Musee des souvenirs.html`, l'ouvrir dans Firefox ou Chrome, cliquer sur « Ouvrir le dossier des photos ». Aucune connexion n'est nécessaire.

**Pour le modifier :**

```bash
npm install
npm run build      # recrée dist/Musee des souvenirs.html
```

Tout le reste (architecture, règles, pièges, état du projet) est dans [`AGENTS.md`](AGENTS.md).

## Crédits

- Textures, modèles et ciels : [Poly Haven](https://polyhaven.com) (CC0). Les photos de démonstration sont des cadrages dans leurs panoramas.
- Textures de la Terre, des nuages et des vagues (`assets/img`) : exemples de [three.js](https://github.com/mrdoob/three.js).
- Polices : Fraunces, Archivo, Archivo Narrow, Special Elite, via Fontsource.
