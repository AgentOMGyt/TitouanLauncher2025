# Minecraft Fabric Launcher Web

Un launcher **Minecraft Fabric** simple avec interface **HTML/CSS/JS**, utilisant Python et Flask.  
Ce projet permet de se connecter avec un compte Microsoft, télécharger automatiquement **Fabric**, **Fabric API** et le mod **Automobility**, puis lancer Minecraft avec ces mods.

---

## Fonctionnalités

- Connexion Microsoft via OAuth.
- Téléchargement automatique de Fabric et des mods nécessaires.
- Interface web moderne (HTML, CSS, JS) au lieu de Tkinter.
- Lancement de Minecraft directement depuis le navigateur.
- Gestion du compte : connexion / déconnexion.

---

## Prérequis

- Python 3.10+  
- [pip](https://pip.pypa.io/en/stable/) pour installer les dépendances
- Minecraft installé sur la machine

---

## Installation

1. Clonez le projet :

```bash
git clone https://github.com/votre-utilisateur/minecraft-fabric-launcher-web.git
cd minecraft-fabric-launcher-web
```
2. Installez les dépendances Python :
```bash
pip install flask requests pillow minecraft-launcher-lib
```
## Utilisation

1. Lancez le script Python :
```bash
python launcher.py
```

2. Votre navigateur s’ouvrira automatiquement à l’adresse :
```bash
http://localhost:8081
```

3. Depuis la page web :

Cliquez sur Connexion Microsoft pour vous connecter.

Cliquez sur ▶ Jouer (Fabric + Mods) pour lancer Minecraft.

Fichiers téléchargés

fabric-api.jar → Fabric API compatible avec Minecraft 1.21.1

automobility.jar → Mod Automobility compatible avec Fabric 1.21.1

Ces fichiers sont stockés dans le dossier mods de votre installation Minecraft.

## Personnalisation

Modifiez FABRIC_VERSION dans launcher.py pour changer la version de Fabric.

Modifiez les URL MOD_AUTOMOBILITY_URL et FABRIC_API_URL pour utiliser d’autres versions des mods.

Licence

Ce projet est libre d’utilisation et modification.
Il est fourni tel quel sans garantie.
