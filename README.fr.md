# Brew Board pour Home Assistant

Les bières en fût, et celles qui fermentent. [Read in English](README.md)

> **Version bêta.** Faite par un brasseur maison dans ses temps libres, sans promesse de soutien.

![Les fûts](docs/images/taps-fr.png)
![Modifier une bière](docs/images/edit-fr.png)

- **Fûts** : autant que tu en as. Nom, style, malts, houblons, densités, IBU, SRM et date de mise en fût. L'alcool est calculé, et le verre prend la couleur de la bière.
- **Fermenteurs** : utilise des capteurs de densité et de température déjà présents dans Home Assistant, comme ceux de l'intégration [Tilt Hydrometer BLE](https://www.home-assistant.io/integrations/tilt_ble/). Ajoute une correction, l'alcool déjà produit, et indique quand les lectures arrêtent.
- **Envois**, tous facultatifs : Brewfather (Custom Stream), LABAQ, ou toute adresse qui accepte ce que l'appli Tilt envoie.
- **Une seule carte** pour tablette murale, ordinateur et cellulaire. Touche une bière pour la modifier.

## Installation

1. Dans Home Assistant, ouvre **Paramètres > Marketplace** (HACS avant la version 2026.11) et ajoute ce dépôt par son lien, comme intégration.
2. Installe **Brew Board** et redémarre Home Assistant.
3. Ouvre **Paramètres > Appareils et services > Ajouter une intégration > Brew Board**. Choisis ton nombre de fûts.
4. Sur la page de Brew Board, utilise **Ajouter un fermenteur** si tu as un densimètre connecté.
5. Recharge la page du navigateur (Ctrl+F5), ou ferme et rouvre l'appli. Sinon, la carte affiche « Erreur de configuration ».
6. Ajoute la carte **Brew Board** à un tableau de bord.

## Carte

| Option | Valeurs | Par défaut |
|---|---|---|
| `view` | `all` (tout), `taps` (fûts), `fermentation` | `all` |
| `columns` | 1 à 6, sur grand écran | automatique |
| `title` | texte | aucun |
| `editable` | `true`, `false` | `true` |

## Bon à savoir

- **Correction** : mets le densimètre dans l'eau du robinet. S'il affiche 1.004 au lieu de 1.000, règle la correction à -0.004.
- **Les envois** se font toutes les 60 minutes par défaut, et jamais plus vite qu'aux 15 minutes. Seules les lectures récentes partent, et celles qui ont été manquées ne sont pas renvoyées.
- **« Dernier envoi »** veut dire que le service a accepté la lecture. Il peut quand même l'ignorer, par exemple si aucun brassin n'est relié au densimètre.
- **Essayé en vrai** avec LABAQ. L'envoi à Brewfather suit leur documentation, mais a seulement été testé avec un faux serveur. Dis-nous s'il fonctionne chez toi.
- **Des bulles d'air** collées au densimètre font lire une densité trop haute. Fais-le tourner doucement pour les décoller.
- **Tes adresses sont des clés privées.** Elles sont cachées dans les journaux et le fichier de diagnostic. Home Assistant les garde sans chiffrement, comme celles des autres intégrations.
- L'alcool est une estimation : (densité initiale - densité finale) x 131,25.

Sans lien avec Tilt, Brewfather ou LABAQ. [Licence MIT](LICENSE).
