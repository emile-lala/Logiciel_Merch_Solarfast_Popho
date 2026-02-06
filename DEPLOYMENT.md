# Guide de Déploiement Windows (Création de .exe)

Ce guide vous explique comment transformer votre application Python en un logiciel exécutable (`.exe`) pour Windows, avec une icône personnalisée sur le bureau.

## Prérequis

1.  **Avoir accès à un PC Windows**. (On ne peut pas créer un .exe Windows depuis un Mac facilement).
2.  **Avoir Python installé** sur le PC Windows.
3.  **Avoir le projet** sur le PC Windows.

## Étape 1 : Préparation de l'icône

1.  L'icône `icon.ico` est déjà incluse dans le dossier du projet.
2.  Vous pouvez l'utiliser directement pour l'étape suivante.

## Étape 2 : Installation des dépendances sur Windows

Ouvrez une invite de commande (CMD ou PowerShell) dans le dossier du projet sur Windows et lancez :

```bash
pip install -r requirements.txt
```

Ceci installera `PyQt6`, `Pillow` et `pyinstaller`.

## Étape 3 : Création de l'exécutable

Lancez la commande suivante pour construire le logiciel. 
**Attention** : Sur Windows, le séparateur pour `--add-data` est un point-virgule `;`.

```bash
pyinstaller --noconfirm --onefile --windowed --icon "icon.ico" --name "SolarFastCreator" --add-data "src/assets;assets" "src/main.py"
```

**Explication des options :**
- `--onefile` : Crée un seul fichier .exe (plus facile à partager).
- `--windowed` : Masque la console noire au lancement.
- `--icon "icon.ico"` : Utilise votre icône pour le fichier .exe.
- `--add-data "src/assets;assets"` : Inclut le dossier des images (T-shirt mockup) dans le logiciel.
- `--name "SolarFastCreator"` : Nom du fichier final.

## Étape 4 : Utilisation

1.  Une fois la commande terminée, allez dans le dossier `dist/` qui vient d'être créé.
2.  Vous y trouverez `SolarFastCreator.exe`.
3.  Vous pouvez déplacer ce fichier où vous voulez (par exemple sur le Bureau) ou créer un raccourci.

## Étape 5 : Créer un raccourci sur le Bureau

Si vous placez l'exe dans un dossier "Program Files" ou autre, et voulez juste un raccourci :
1.  Faites un clic-droit sur `SolarFastCreator.exe`.
2.  Choisissez **"Envoyer vers"** > **"Bureau (créer un raccourci)"**.
3.  L'icône devrait apparaître sur votre bureau !

## Dépannage

- **Erreur "assets not found"** : Assurez-vous d'avoir bien mis `--add-data "src/assets;assets"`.
- **L'antivirus bloque le fichier** : Les .exe non signés sont parfois bloqués par Windows Defender. Vous devrez peut-être "Autoriser" l'application.
