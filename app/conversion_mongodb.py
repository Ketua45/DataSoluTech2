#!/usr/bin/env python
# coding: utf-8

import os
import pandas as pd
from pymongo import MongoClient

# --- Fonction : conversion de colonnes en dates ---
def convertir_colonnes_dates(df, colonnes, format="%Y-%m-%d"):
    """
    Convertit une ou plusieurs colonnes d'un DataFrame en format datetime.
    """
    for col in colonnes:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], format=format, errors='coerce')
        else:
            print(f"Colonne '{col}' introuvable dans le DataFrame.")
    return df


# --- Fonction : test de connexion MongoDB ---
def tester_connexion_mongo(client):
    """
    Teste la connexion à MongoDB et affiche le statut du serveur.
    
    Paramètre
    ---------
    client : MongoClient
        Instance du client MongoDB connecté à la base.
    
    Retour
    ------
    bool
        True si la connexion réussit, False sinon.
    """
    try:
        info = client.admin.command("ping")
        print("Connexion MongoDB réussie :", info)
        status = client.admin.command("serverStatus")
        print("Uptime (sec):", status.get("uptime", "?"))
        return True
    except Exception as e:
        print("Erreur de connexion MongoDB :", e)
        return False

# --- Fonction : normalisation des noms de colonnes ---
def normage_nom_colonne(df):
    """
    Nettoie et normalise les noms de colonnes d'un DataFrame :
    - supprime les espaces avant/après
    - remplace les espaces internes par des underscores
    - supprime les caractères spéciaux
    - met tout en minuscules
    """
    df.columns = (
        df.columns
          .str.strip()
          .str.replace(' ', '_')
          .str.replace('[^0-9a-zA-Z_]', '', regex=True)
          .str.lower()
    )
    return df


# --- Chargement CSV ---
csv_path = "Projet5_DataSoluTech/healthcare_dataset_clean.csv"
data_medicales = pd.read_csv(csv_path)

# Nettoyage / ajustements
data_medicales = data_medicales.rename(columns={"Unnamed: 0": "patient_id"})
data_medicales['patient_id'] = data_medicales['patient_id'] + 1

# Conversion des dates via la fonction
data_medicales = convertir_colonnes_dates(
    data_medicales,
    ["Date of Admission", "Discharge Date"]
)



# Normalisation des noms de colonnes

normage_nom_colonne(data_medicales)
#data_medicales.columns = (
#    data_medicales.columns.str.strip()
#              .str.replace(' ', '_')
#              .str.replace('[^0-9a-zA-Z_]', '', regex=True)
#              .str.lower()
#)

# --- Paramètres MongoDB ---
mongo_host = "mongo"
mongo_port = 27017
mongo_user = "admin"
mongo_pass = "admin"
auth_db = "admin"

mongo_url = f"mongodb://{mongo_user}:{mongo_pass}@{mongo_host}:{mongo_port}/{auth_db}?authSource={auth_db}"
client = MongoClient(mongo_url)

# Test de connexion via la fonction
if not tester_connexion_mongo(client):
    print("Arrêt du script : connexion MongoDB échouée.")
    exit(1)

# --- Insertion dans MongoDB ---
nom_base = "donnees_medicales"
nom_collection = "patients"
coll = client[nom_base][nom_collection]

records = data_medicales.to_dict(orient="records")

if records:
    try:
        coll.insert_many(records, ordered=False)
        print(f"{len(records)} documents insérés dans '{nom_collection}'.")
    except Exception as e:
        print("Erreur insert_many:", e)
else:
    print("Aucun enregistrement à insérer.")

# --- Vérifications rapides de la base ---
db = client[nom_base]
print("\nCollections de la base :", db.list_collection_names())

for coll_name in db.list_collection_names():
    try:
        stats = db.command("collStats", coll_name)
        print(f" - {coll_name}: {stats.get('count', '?')} documents, {stats.get('size', '?')} octets")
    except Exception as e:
        print("Erreur collStats pour", coll_name, ":", e)

# Quelques requêtes exemples
try:
    print("\nExemple find_one (Cancer):", coll.find_one({"medical_condition": "Cancer"}))
    print("Exemple find_one (Diabetes & B-):", coll.find_one({"medical_condition": "Diabetes", "blood_type": "B-"}, {"_id": 0}))
except Exception as e:
    print("Erreur lors des requêtes d'exemple:", e)

# --- Analyse des doublons ---
recherche_doublons_id = [
    {"$match": {"id": {"$exists": True, "$nin": [None, ""]}}},
    {"$group": {"_id": "$id", "count": {"$sum": 1}}},
    {"$match": {"count": {"$gt": 1}}},
    {"$sort": {"count": -1}},
]

try:
    doublons = list(coll.aggregate(recherche_doublons_id))
    print("\n=== Analyse des doublons ===")
    if not doublons:
        print("Aucun doublon trouvé.")
    else:
        print(f"{len(doublons)} valeurs dupliquées trouvées :")
        for d in doublons[:10]:
            print(f" - {d['_id']} ({d['count']} occurrences)")
except Exception as e:
    print("Erreur analyse doublons:", e)

# --- Étude des champs ---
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

# --- Valeurs nulles ---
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

# --- Types de champs ---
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
