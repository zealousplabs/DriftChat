<p align="center"><img src="banner.jpg" alt="DriftChat · ZealousP Labs" width="100%"></p>

<p align="center"><a href="README.md">English</a> &nbsp; · &nbsp; <a href="README.ar.md">العربية</a> &nbsp; · &nbsp; <a href="README.es.md">Español</a> &nbsp; · &nbsp; <strong>Français</strong></p>

<h1 align="center">Gardez Discord à l’écran pendant une partie ou une vidéo.</h1>
<p align="center">Suivez jusqu’à quatre salons en surimpression transparente. Vos clics atteignent directement le jeu ou la vidéo.</p>

<p align="center">
  <a href="https://github.com/zealousplabs/DriftChat/releases/tag/v0.9.1"><strong>v0.9.1 · Beta</strong></a> &nbsp; · &nbsp;
  <a href="#demo">Démo</a> &nbsp; · &nbsp;
  <a href="#start">Premiers pas</a> &nbsp; · &nbsp;
  <a href="#faq">Aide</a> &nbsp; · &nbsp;
  <a href="docs/USAGE.md">Guide utilisateur</a>
</p>

> [!IMPORTANT]
> **Accès à la bêta** — La démo hors ligne est ouverte à tous. Pour lire les messages en direct, il faut l’application de bureau Discord et une invitation de testeur acceptée. [Demander une invitation](mailto:zealousplabs@gmail.com?subject=DriftChat%20beta)

<p align="center">
  <a href="https://github.com/zealousplabs/DriftChat/releases/download/v0.9.1/DriftChat-0.9.1-Windows-x64-Setup.exe"><img src="docs/media/get-windows.svg" width="225" alt="Télécharger · Windows x64 (.exe)"></a>
  &nbsp;
  <a href="https://github.com/zealousplabs/DriftChat/releases/download/v0.9.1/DriftChat-0.9.1-Linux-x64.AppImage"><img src="docs/media/get-linux.svg" width="225" alt="Télécharger · Linux x64 (.AppImage)"></a>
</p>

<p align="center">Les deux fichiers ne sont pas signés. <a href="docs/USAGE.md#installation-and-display-troubleshooting">Vérifier le téléchargement</a> · <a href="CHANGELOG.md">Notes de version</a></p>

<a name="demo"></a>

## Démo

![Messages fictifs sous Linux. Découvrez les messages, les réglages et le raccourci pour effacer la discussion.](docs/media/DriftChat-demo.gif)

Messages fictifs sous Linux. Découvrez les messages, les réglages et le raccourci pour effacer la discussion. [Capture fixe](docs/media/overlay.jpg)

<a name="start"></a>

## Premiers pas

1. Sous Windows, lancez le programme d’installation. WebView2 est nécessaire. Sous Linux, gardez l’AppImage dans un dossier permanent, autorisez son exécution dans Propriétés → Permissions puis ouvrez-la.
2. Sélectionnez **Essayer** pour voir la démo sans Discord. Pour le direct, ouvrez Discord sur votre ordinateur avec le compte invité, choisissez **Connexion à Discord**, puis un serveur et un salon textuel.
3. Désactivez **Clics traversants** pour déplacer et redimensionner la fenêtre. Réactivez cette option et réduisez le panneau dans la zone de notification. Si la zone de notification est disponible, DriftChat y reste actif à la fermeture du panneau. Choisissez Quitter dans le menu de son icône pour arrêter l’application.

**Nouveautés de la version 0.9.1** · Les GIF Discord sont activés par défaut. Les liens GIF et AVIF externes sont facultatifs dans Paramètres → Outils de chat → Messages. Si vous les activez, les sites externes peuvent voir votre IP et l’URL demandée. Dans Bureau, vous pouvez désactiver la réduction à la fermeture ou activer l’élargissement automatique de la fenêtre.

## Personnalisation

| Outils de discussion | Profils de jeu |
| --- | --- |
| [![Outils de discussion](docs/media/tools.png)](docs/media/tools.png) | [![Profils de jeu](docs/media/gaming.png)](docs/media/gaming.png) |
| Filtrez les bots et les mots-clés, surlignez les mentions et ajustez la taille, l’espacement et l’opacité du texte. | Enregistrez une disposition par jeu, changez de profil ou associez un raccourci à votre Stream Deck. |

**Combinez les salons.** Utilisez ＋ pour épingler jusqu’à trois salons en plus du salon actif. L’étoile enregistre un favori sans vous y abonner.

**Créez votre style.** Choisissez le thème clair ou sombre et la couleur d’accent. Réglez l’opacité du fond à zéro pour ne garder que le texte.

| Raccourci par défaut | Action |
| --- | --- |
| <kbd>Ctrl + Alt + O</kbd> | Afficher ou masquer la fenêtre flottante |
| <kbd>Ctrl + Alt + L</kbd> | Activer ou désactiver les clics traversants |
| <kbd>Ctrl + Alt + H</kbd> | Masquer et effacer les messages |
| <kbd>Ctrl + Alt + P</kbd> | Suspendre ou reprendre la réception |

<a name="faq"></a>

## Questions fréquentes

<details>
<summary><strong>Faut-il ajouter un bot au serveur ?</strong></summary>

Non. DriftChat utilise l’application de bureau Discord sur votre ordinateur. La version web seule ne suffit pas.

</details>

<details>
<summary><strong>Pourquoi Discord affiche-t-il invalid_scope ?</strong></summary>

Vérifiez que le compte connecté sur l’ordinateur a accepté l’invitation de testeur. Le téléchargement seul ne donne pas accès au direct.

</details>

<details>
<summary><strong>Pourquoi la fenêtre disparaît-elle en jeu ?</strong></summary>

Essayez le mode fenêtré ou sans bordure. Sous Linux, Wayland peut limiter le positionnement et les raccourcis globaux. Essayez X11 ou XWayland.

</details>

<details>
<summary><strong>Mes spectateurs voient-ils mes messages ?</strong></summary>

La capture d’écran peut inclure la discussion. Vérifiez l’aperçu du direct. Ctrl + Alt + H masque et efface les messages, mais le panneau de contrôle reste visible.

</details>

## Confidentialité

DriftChat traite les messages localement. Aucun message ni statistique d’utilisation ne sont envoyés à ZealousP Labs. Discord gère l’autorisation et les médias demandés. Les recherches facultatives de mises à jour contactent GitHub. Les préférences et favoris restent sur votre appareil.

[Politique de confidentialité](PRIVACY.md) · [Conditions](https://zealousp.com/driftchat-terms.html) · [Revue de sécurité](docs/REVIEW.md) · [Signaler un problème de sécurité en privé](SECURITY.md)

---

[Signaler un bug](https://github.com/zealousplabs/DriftChat/issues/new?template=bug.yml) · [Proposer une fonctionnalité](https://github.com/zealousplabs/DriftChat/issues/new?template=feature.yml) · [Contribuer](CONTRIBUTING.md) · [Compiler](docs/BUILD.md)

<p align="center"><a href="https://zealousp.com/#driftchat">ZealousP Labs</a> &nbsp; · &nbsp; <a href="mailto:zealousplabs@gmail.com">Assistance</a> &nbsp; · &nbsp; <a href="https://ko-fi.com/zealousplabs">Ko-fi</a></p>
<p align="center"><sub>Projet indépendant de ZealousP Labs, sans affiliation avec Discord ni approbation de sa part.</sub></p>
