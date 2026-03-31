FROM python:3.11-slim

WORKDIR /app

# Copier les dépendances d'abord (cache Docker)
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copier tout le projet
COPY . .

# Créer le dossier ressources si absent
RUN mkdir -p ressources

# Exposer le port Flask
EXPOSE 5000

# Par défaut : lancer le serveur Flask
CMD ["python", "interface/app.py"]