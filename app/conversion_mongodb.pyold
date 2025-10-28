#!/usr/bin/env python
# coding: utf-8

import pandas as pd
from pymongo import MongoClient

# --- Chargement CSV ---
# Remplacez ce chemin par le chemin réel de votre fichier CSV
csv_path = "/data/healthcare_dataset_clean.csv"
data_medicales = pd.read_csv(csv_path)

# Nettoyage / ajustements
data_medicales = data_medicales.rename(columns={"Unnamed: 0": "patient_id"})
data_medicales['patient_id'] = data_medicales['patient_id'] + 1

# Conversion des dates (adapte le format si nécessaire)
data_medicales["Date of Admission"] = pd.to_datetime(data_medicales["Date of Admission"], format="%Y-%m-%d", errors='coerce')
data_medicales["Discharge Date"] = pd.to_datetime(data_medicales["Discharge Date"], format="%Y-%m-%d", errors='coerce')

# Normalisation des noms de colonnes
data_medicales.columns = (
    data_medicales.columns.str.strip()
              .str.replace(' ', '_')
              .str.replace('[^0-9a-zA-Z_]', '', regex=True)
              .str.lower()
)

# --- Paramètres MongoDB (mot de passe codé) ---
# Remplacez admin/adminpass et host si besoin
mongo_host = "mongo"  # ou "localhost" / IP
mongo_port = 27017
mongo_user = "admin"
mongo_pass = "adminpass"  # MOT DE PASSE DANS LE CODE (changer)
auth_db = "admin"

mongo_url = "mongodb://admin:admin@mongo:27017/admin?authSource=admin"
client = MongoClient(mongo_url)

nom_base = "donnees_medicales"
nom_collection = "patients"

# Connexion
client = MongoClient(mongo_url)
try:
    info = client.admin.command("ping")
    print("Connexion réussie :", info)
except Exception as e:
    print("Erreur de connexion :", e)

status = client.admin.command("serverStatus")
print("Uptime (sec):", status["uptime"])

coll = client[nom_base][nom_collection]

# Conversion DataFrame -> liste de records et insertion
records = data_medicales.to_dict(orient="records")

if records:
    try:
        coll.insert_many(records, ordered=False)
        print(f"Insérés: {len(records)} documents.")
    except Exception as e:
        print("Erreur insert_many:", e)
else:
    print("Aucun enregistrement à insérer.")

# --- Vérifications rapides de la base ---
db = client[nom_base]
print("Collections de la base :", db.list_collection_names())

for coll_name in db.list_collection_names():
    try:
        stats = db.command("collStats", coll_name)
        print(f"Collection {coll_name}: {stats.get('count', '?')} documents, {stats.get('size', '?')} octets")
    except Exception as e:
        print("Erreur collStats pour", coll_name, ":", e)

# Quelques requêtes exemples
try:
    print("Exemple find_one (Cancer):", coll.find_one({"medical_condition": "Cancer"}))
    print("Exemple find_one (Diabetes & B-):", coll.find_one({"medical_condition": "Diabetes", "blood_type": "B-"}, {"_id": 0}))
except Exception as e:
    print("Erreur lors des requêtes d'exemple:", e)

# Analyse rapide de doublons (par champ 'id' s'il existe)
recherche_doublons_id = [
    {"$match": {"id": {"$exists": True, "$nin": [None, ""]}}},
    {"$group": {"_id": "$id", "count": {"$sum": 1}}},
    {"$match": {"count": {"$gt": 1}}},
    {"$sort": {"count": -1}},
]

try:
    doublons = list(coll.aggregate(recherche_doublons_id))
    print("=== Analyse des doublons ===")
    if not doublons:
        print("Aucun doublon trouvé.")
    else:
        print(f"{len(doublons)} valeurs dupliquées trouvées :")
        for d in doublons[:10]:
            print(f" - {d['_id']} ({d['count']} occurrences)")
except Exception as e:
    print("Erreur analyse doublons:", e)

# Étude champs / valeurs nulles / types (mêmes pipelines que précédemment)
etudes_champs = [
    {"$project": {"fields": {"$objectToArray": "$$ROOT"}}},
    {"$unwind": "$fields"},
    {"$group": {"_id": "$fields.k", "count": {"$sum": 1}}},
    {"$sort": {"count": -1}}
]

try:
    res = list(coll.aggregate(etudes_champs))
    print("\n=== Analyse champs ===")
    for r in res:
        print(f"{r['_id']}: {r['count']} documents avec ce champ")
except Exception as e:
    print("Erreur etudes_champs:", e)

check_valeurs_nulles = [
    {"$project": {"fields": {"$objectToArray": "$$ROOT"}}},
    {"$unwind": "$fields"},
    {"$match": {"$or": [{"fields.v": None}, {"fields.v": ""}]}},
    {"$group": {"_id": "$fields.k", "count": {"$sum": 1}}},
    {"$sort": {"count": -1}}
]

try:
    res = list(coll.aggregate(check_valeurs_nulles))
    print("\n=== Valeurs nulles ou vides par champ ===")
    for r in res:
        print(f"{r['_id']}: {r['count']} documents")
except Exception as e:
    print("Erreur check_valeurs_nulles:", e)

type_champs = [
    {"$limit": 10000},
    {"$project": {
        "fields": {
            "$map": {
                "input": {"$objectToArray": "$$ROOT"},
                "as": "f",
                "in": {"k": "$$f.k", "v": {"$type": "$$f.v"}}
            }
        }
    }},
    {"$unwind": "$fields"},
    {"$group": {"_id": "$fields.k", "types": {"$addToSet": "$fields.v"}}},
    {"$sort": {"_id": 1}}
]

try:
    res = list(coll.aggregate(type_champs))
    print("\n=== Types détectés par champ ===")
    for r in res:
        print(f"{r['_id']}: {', '.join(r['types'])}")
except Exception as e:
    print("Erreur type_champs:", e)
