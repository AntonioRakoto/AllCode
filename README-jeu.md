
## Structure du projet

```
├── generator.py              # Génère le dataset
├── notebook.ipynb             # EDA + entraînement des modèles
├── ressources/
│   ├── dataset.csv            # Dataset généré
│   ├── model_xwins.pkl        # Modèle prédiction victoire X
│   ├── model_draw.pkl         # Modèle prédiction match nul
│   └── scaler.pkl             # StandardScaler
└── interface/
    ├── app.py                 # Backend Flask
    ├── index.html             # Frontend du jeu
    └── README-jeu.md          # Ce fichier
```

## API

- `GET /health` → `{"status": "ok"}`
- `POST /predict` → `{"best_move": 4}`
  - Body : `{"board": [0,0,0,0,0,0,0,0,0], "mode": "ml"|"hybrid"}`
