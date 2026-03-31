import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import joblib
import os

# Chemin ABSOLU vers le dossier ressources
BASE = os.path.dirname(os.path.abspath(__file__))
RESSOURCES = BASE  # on sauvegarde directement dans ce dossier

# 1️Charger les données
data_path = os.path.join(BASE, 'dataset.csv')
data = pd.read_csv(data_path)

print("Colonnes du dataset :", data.columns)

# 2️Features et labels
X = data.drop(['x_wins', 'is_draw'], axis=1)
y_xwins = data['x_wins']
y_draw = data['is_draw']

# 3️Normalisation
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 4️Modèle X gagne
model_xwins = RandomForestClassifier(n_estimators=100, random_state=42)
model_xwins.fit(X_scaled, y_xwins)

joblib.dump(model_xwins, os.path.join(RESSOURCES, 'model_xwins.pkl'))
print("✅ model_xwins.pkl créé")

# 5️ Modèle Draw
model_draw = RandomForestClassifier(n_estimators=100, random_state=42)
model_draw.fit(X_scaled, y_draw)

joblib.dump(model_draw, os.path.join(RESSOURCES, 'model_draw.pkl'))
print("✅ model_draw.pkl créé")

# 6️ Sauvegarde scaler
joblib.dump(scaler, os.path.join(RESSOURCES, 'scaler.pkl'))
print("✅ scaler.pkl créé")

print("\n Tous les modèles ont été générés avec succès !")