# README – Lancement de l’environnement MongoDB Docker

## 1. Extraction de l’archive

```bash
tar xzf datasolutech_docker_env.tar.gz
cd datasolutech
```

## 2. Vérification et modification des identifiants MongoDB

Avant de démarrer, modifier si nécessaire les identifiants dans `docker-compose.yml` :

```yaml
MONGO_INITDB_ROOT_USERNAME: admin
MONGO_INITDB_ROOT_PASSWORD: admin
```

Ces identifiants seront utilisés par les scripts Python pour se connecter à la base.

## 3. Lancement des conteneurs

```bash
docker compose up -d --build
```

Cette commande lance les services définis dans `docker-compose.yml` :
- **mongo** : service de base de données MongoDB
- **etl** : service exécutant le script `conversion_mongodb.py`, qui charge les données du CSV dans la base

## 4. Vérification de l’initialisation

Une fois les conteneurs démarrés, vérifier les logs du service ETL :

```bash
docker logs -f etl
```

Cela permet de s’assurer que le chargement du fichier CSV a bien été effectué sans erreur.

## 5. Lancement du script de sécurisation

Une fois la base initialisée, exécuter le script `securisation.py` pour appliquer la configuration de sécurité et créer les utilisateurs nécessaires :

```bash
docker compose run --rm etl python /app/securisation.py
```

Le script se connecte au serveur MongoDB et met en place les rôles et utilisateurs définis dans le code.

## 6. Vérification de la connexion MongoDB (optionnel)

Si `mongosh` est installé sur la machine hôte, il est possible de vérifier la base :

```bash
mongosh "mongodb://admin:<mot_de_passe>@localhost:27017/admin?authSource=admin"
```

Puis dans la console MongoDB :

```javascript
show dbs;
use <nom_de_la_base>;
show collections;
db.<nom_collection>.findOne();
```

## 7. Arrêt et nettoyage (si nécessaire)

Pour arrêter et supprimer les conteneurs :

```bash
docker compose down
```

Pour supprimer les volumes (et donc les données) :

```bash
docker volume rm datasolutech_mongo_data
```

