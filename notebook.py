"""
Script Python qui génère notebook.ipynb (EDA + ML complet)
"""
import json

cells = []

def add_md(source):
    cells.append({"cell_type":"markdown","metadata":{},"source":[s+"\n" for s in source.split("\n")]})

def add_code(source):
    cells.append({"cell_type":"code","metadata":{},"source":[s+"\n" for s in source.split("\n")],"outputs":[],"execution_count":None})

# --- EDA ---
add_md("# Morpion ML — EDA et Modèles\n## Étape 1 : Analyse exploratoire")

add_code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
import joblib
import warnings
warnings.filterwarnings('ignore')
sns.set_theme(style='darkgrid')""")

add_code("""df = pd.read_csv('ressources/dataset.csv')
print(f"Shape: {df.shape}")
print(f"Types:\\n{df.dtypes}")
print(f"Valeurs nulles: {df.isnull().sum().sum()}")
df.head()""")

add_code("""fig, axes = plt.subplots(1, 2, figsize=(10, 4))
df['x_wins'].value_counts().plot(kind='bar', ax=axes[0], color=['#e74c3c','#2ecc71'])
axes[0].set_title('Distribution de x_wins')
axes[0].set_xticklabels(['O gagne/Nul (0)','X gagne (1)'], rotation=0)
df['is_draw'].value_counts().plot(kind='bar', ax=axes[1], color=['#3498db','#f39c12'])
axes[1].set_title('Distribution de is_draw')
axes[1].set_xticklabels(['Pas nul (0)','Nul (1)'], rotation=0)
plt.tight_layout()
plt.savefig('ressources/distribution.png', dpi=150)
plt.show()""")

add_code("""features = [f'c{i}_{t}' for i in range(9) for t in ['x','o']]
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
sns.heatmap(df[features].corrwith(df['x_wins']).values.reshape(9,2),
            annot=True, fmt='.2f', xticklabels=['X','O'],
            yticklabels=[f'Case {i}' for i in range(9)], ax=axes[0], cmap='RdBu_r')
axes[0].set_title('Corrélation features vs x_wins')
sns.heatmap(df[features].corrwith(df['is_draw']).values.reshape(9,2),
            annot=True, fmt='.2f', xticklabels=['X','O'],
            yticklabels=[f'Case {i}' for i in range(9)], ax=axes[1], cmap='RdBu_r')
axes[1].set_title('Corrélation features vs is_draw')
plt.tight_layout()
plt.savefig('ressources/heatmap_corr.png', dpi=150)
plt.show()""")

add_code("""# Case la plus occupée par X quand x_wins=1
wins = df[df['x_wins']==1]
x_cols = [f'c{i}_x' for i in range(9)]
occupation = wins[x_cols].mean()
print("Occupation moyenne par case (X) quand x_wins=1:")
print(occupation)
print(f"\\nCase la plus occupée par X : case {occupation.values.argmax()}")

# Grille 3x3
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
for ax, label, cols in [(axes[0], 'X (x_wins=1)', x_cols),
                         (axes[1], 'O (x_wins=1)', [f'c{i}_o' for i in range(9)])]:
    vals = wins[cols].mean().values.reshape(3,3)
    sns.heatmap(vals, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax,
                xticklabels=['Col0','Col1','Col2'], yticklabels=['Lig0','Lig1','Lig2'])
    ax.set_title(f'Occupation {label}')
plt.tight_layout()
plt.savefig('ressources/grille_occupation.png', dpi=150)
plt.show()""")

# --- Étape 2 : Baseline ---
add_md("## Étape 2 : Régression Logistique (Baseline)")

add_code("""features = [f'c{i}_{t}' for i in range(9) for t in ['x','o']]
X = df[features].values
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

resultats = []

for cible in ['x_wins', 'is_draw']:
    y = df[cible].values
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, stratify=y, random_state=42)

    model = LogisticRegression(max_iter=1000, random_state=42)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    resultats.append({'Modèle': 'LogisticRegression', 'Cible': cible, 'Accuracy': acc, 'F1': f1})
    print(f"--- {cible} ---")
    print(f"Accuracy: {acc:.4f}, F1: {f1:.4f}")

    # Matrice de confusion
    fig, ax = plt.subplots(figsize=(5,4))
    sns.heatmap(confusion_matrix(y_test, y_pred), annot=True, fmt='d', cmap='Blues', ax=ax)
    ax.set_title(f'Confusion Matrix — {cible}')
    ax.set_xlabel('Prédit'); ax.set_ylabel('Réel')
    plt.tight_layout()
    plt.show()

    # Coefficients sur grille 3x3
    coefs = model.coef_[0]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    coef_x = coefs[0::2].reshape(3,3)
    coef_o = coefs[1::2].reshape(3,3)
    sns.heatmap(coef_x, annot=True, fmt='.2f', cmap='RdBu_r', ax=axes[0])
    axes[0].set_title(f'Coefs ci_x — {cible}')
    sns.heatmap(coef_o, annot=True, fmt='.2f', cmap='RdBu_r', ax=axes[1])
    axes[1].set_title(f'Coefs ci_o — {cible}')
    plt.tight_layout()
    plt.show()""")

# --- Étape 3 : Modèles avancés ---
add_md("## Étape 3 : Modèles avancés")

add_code("""modeles = {
    'DecisionTree': DecisionTreeClassifier(random_state=42),
    'RandomForest': RandomForestClassifier(n_estimators=100, random_state=42),
    'GradientBoosting': GradientBoostingClassifier(n_estimators=100, random_state=42),
    'MLP': MLPClassifier(hidden_layer_sizes=(64,32), max_iter=500, random_state=42),
}

best_models = {}

for cible in ['x_wins', 'is_draw']:
    y = df[cible].values
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, stratify=y, random_state=42)

    best_f1 = 0
    for nom, model in modeles.items():
        model_clone = type(model)(**model.get_params())
        model_clone.fit(X_train, y_train)
        y_pred = model_clone.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        resultats.append({'Modèle': nom, 'Cible': cible, 'Accuracy': acc, 'F1': f1})
        if f1 > best_f1:
            best_f1 = f1
            best_models[cible] = model_clone

print("\\n=== TABLEAU COMPARATIF ===")
res_df = pd.DataFrame(resultats)
pivot = res_df.pivot_table(index='Modèle', columns='Cible', values=['Accuracy','F1'])
print(pivot.to_string())
print(f"\\nMeilleur modèle x_wins: {type(best_models['x_wins']).__name__}")
print(f"Meilleur modèle is_draw: {type(best_models['is_draw']).__name__}")""")

# --- Étape 4 : Sauvegarde ---
add_md("## Étape 4 : Sauvegarde des modèles")

add_code("""# Ré-entraîner les meilleurs modèles sur TOUT le dataset
for cible in ['x_wins', 'is_draw']:
    y = df[cible].values
    best_models[cible].fit(X_scaled, y)

joblib.dump(best_models['x_wins'], 'ressources/model_xwins.pkl')
joblib.dump(best_models['is_draw'], 'ressources/model_draw.pkl')
joblib.dump(scaler, 'ressources/scaler.pkl')
print("Modèles sauvegardés dans ressources/")
print(f"  model_xwins.pkl : {type(best_models['x_wins']).__name__}")
print(f"  model_draw.pkl  : {type(best_models['is_draw']).__name__}")
print(f"  scaler.pkl      : StandardScaler")""")

# Écrire le notebook
nb = {"nbformat":4,"nbformat_minor":5,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python","version":"3.10.0"}},"cells":cells}
with open("/mnt/documents/notebook.ipynb","w") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("notebook.ipynb généré")
