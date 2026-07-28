# Système de Quiz en Ligne — Terminal

Ce projet est un quiz interactif en terminal écrit en Python.

Fichiers principaux
- `main.py` : le programme principal (quiz, admin, historique).
- `questions.json` : questions de départ (modifiable via le mode admin).
- `history.csv` : fichier généré contenant l'historique des scores.

Exécution

1. Ouvrir un terminal (PowerShell recommandé sous Windows).
2. Se placer dans le dossier du projet :

```powershell
cd "c:\Users\HP\Desktop\SIR3\Projet Online Quiz System"
```

3. Lancer le quiz :

```powershell
python main.py
```

Notes
- Le mode admin est protégé par le mot de passe par défaut `admin`.
- Chaque question a un temps limite de 15 secondes.
- Les résultats sont enregistrés dans `history.csv`.

Améliorations possibles
- Interface graphique (Tkinter / CustomTkinter).
- Limiter l'accès admin par variable d'environnement.
- Tests unitaires et validation des entrées.
