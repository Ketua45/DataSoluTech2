FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# On copie les deux scripts
COPY conversion_mongodb.py securisation.py ./

# Par défaut, la commande est définie depuis docker-compose (service etl)

