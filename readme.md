Parfait 👍 Voici ton **README complet**, intégralement en **Markdown pur**, sans emoji, combinant toutes les sections que nous avons construites :

* déploiement Docker,
* sécurisation,
* authentification et rôles,
* schéma complet de la base de données.

---

````markdown
# README – Déploiement de l’environnement MongoDB avec Docker

## 1. Extraction de l’archive

```bash
tar xzf datasolutech_docker_env.tar.gz
cd datasolutech
````

## 2. Configuration des identifiants MongoDB

Avant de démarrer, vérifiez et ajustez les identifiants dans le fichier `docker-compose.yml` :

```yaml
MONGO_INITDB_ROOT_USERNAME: admin
MONGO_INITDB_ROOT_PASSWORD: xxxxx
```

Ces identifiants seront utilisés par les scripts Python pour se connecter à la base.

## 3. Lancement des conteneurs

```bash
docker compose up -d --build
```

Cette commande lance les services définis dans `docker-compose.yml` :

* **mongo** : service de base de données MongoDB
* **etl** : service exécutant le script `conversion_mongodb.py`, qui charge les données du CSV dans la base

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

Le script se connecte au serveur MongoDB et met en place les rôles et utilisateurs définis ci-dessous.

## 6. Système d’authentification et rôles MongoDB

L’environnement MongoDB utilise un système d’authentification basé sur des rôles afin de contrôler précisément les accès et permissions des utilisateurs.

### SuperAdmin

* Utilise le rôle prédéfini `root`
* Peut administrer **toutes les bases de données** du serveur
* Stocké dans la collection `admin`
* Gère la création et la suppression d’utilisateurs, de bases et de rôles

### adminMed

* Utilise le rôle prédéfini `dbOwner`
* Gère la base de données **donnees_medicales**
* Dispose des droits complets sur cette base : création, modification et suppression de collections et de documents

### editor

* Rôle personnalisé
* Peut **lire, créer et modifier** les documents de la collection `patients`
* Ne peut pas supprimer de documents ni modifier la structure de la base

### reader

* Rôle personnalisé
* Peut **lire uniquement** les documents de la collection `patients`
* Ne peut pas modifier ni créer de nouveaux documents

### Sécurisation

* Authentification obligatoire pour tous les utilisateurs
* Mots de passe requis pour chaque rôle
* Création automatique des utilisateurs et des rôles lors de l’exécution du script `securisation.py`

## 7. Schéma de la base de données

La base **donnees_medicales** contient la collection **patients**, dans laquelle chaque document représente un enregistrement patient complet avec ses informations médicales, administratives et de facturation.

### Structure de la base

```
donnees_medicales
└── patients
    ├── _id : ObjectId
    ├── patient_id : int
    ├── name : string
    ├── age : int
    ├── gender : string
    ├── blood_type : string
    ├── medical_condition : string
    ├── date_of_admission : date
    ├── doctor : string
    ├── hospital : string
    ├── insurance_provider : string
    ├── billing_amount : double
    ├── room_number : int
    ├── admission_type : string
    ├── discharge_date : date
    ├── medication : string
    └── test_results : string
```

### Description des champs

| Champ                | Type     | Description                                           |
| -------------------- | -------- | ----------------------------------------------------- |
| `_id`                | ObjectId | Identifiant unique généré automatiquement par MongoDB |
| `patient_id`         | int      | Identifiant interne du patient                        |
| `name`               | string   | Nom complet du patient                                |
| `age`                | int      | Âge du patient                                        |
| `gender`             | string   | Sexe du patient                                       |
| `blood_type`         | string   | Groupe sanguin                                        |
| `medical_condition`  | string   | Pathologie principale du patient                      |
| `date_of_admission`  | date     | Date d’admission à l’hôpital                          |
| `doctor`             | string   | Nom du médecin référent                               |
| `hospital`           | string   | Établissement de prise en charge                      |
| `insurance_provider` | string   | Compagnie d’assurance du patient                      |
| `billing_amount`     | double   | Montant de la facturation associée                    |
| `room_number`        | int      | Numéro de la chambre d’hospitalisation                |
| `admission_type`     | string   | Type d’admission (planifiée, urgente, etc.)           |
| `discharge_date`     | date     | Date de sortie du patient                             |
| `medication`         | string   | Médicament prescrit ou administré                     |
| `test_results`       | string   | Résultats des examens médicaux                        |

### Exemple de document

```json
{
  "_id": { "$oid": "68ecf1ecef73c696c7cd7fdf" },
  "patient_id": 1,
  "name": "Bobby Jackson",
  "age": 30,
  "gender": "Male",
  "blood_type": "B-",
  "medical_condition": "Cancer",
  "date_of_admission": { "$date": "2024-01-31T00:00:00Z" },
  "doctor": "Matthew Smith",
  "hospital": "Sons and Miller",
  "insurance_provider": "Blue Cross",
  "billing_amount": 18856.28,
  "room_number": 328,
  "admission_type": "Urgent",
  "discharge_date": { "$date": "2024-02-02T00:00:00Z" },
  "medication": "Paracetamol",
  "test_results": "Normal"
}
```

## 8. Vérification de la connexion MongoDB (optionnel)

Si `mongosh` est installé sur la machine hôte :

```bash
mongosh "mongodb://admin:<mot_de_passe>@localhost:27017/admin?authSource=admin"
```

Puis dans la console :

```javascript
show dbs;
use donnees_medicales;
show collections;
db.patients.findOne();
```

## 9. Arrêt et nettoyage (si nécessaire)

Pour arrêter et supprimer les conteneurs :

```bash
docker compose down
```

Pour supprimer les volumes (et donc les données) :

```bash
docker volume rm datasolutech_mongo_data
```

```


