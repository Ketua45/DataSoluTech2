#!/usr/bin/env python
# coding: utf-8

import pandas as pd
from pymongo import MongoClient
import getpass
import sys

# ========================
# Connexion à MongoDB
# ========================

username = input("Nom d'utilisateur : ")
password = getpass.getpass("Mot de passe : ")
database = input("Base de données : ")
collection_name = input("Nom de la collection : ")
csv_path = input("Chemin du fichier CSV à comparer : ")

uri = f"mongodb://{username}:{password}@localhost:27017/?authSource={database}"

try:
    client = MongoClient(uri)
    db = client[database]
    coll = db[collection_name]
    print("\nConnexion réussie ! Collections disponibles :", db.list_collection_names())
except Exception as e:
    print("Erreur de connexion :", e)
    sys.exit(1)

# ========================
# Fonctions utilitaires
# ========================

def normage_nom_colonne(df):
    """Nettoie et normalise les noms de colonnes d'un DataFrame"""
    df.columns = (
        df.columns
          .str.strip()
          .str.replace(' ', '_')
          .str.replace('[^0-9a-zA-Z_]', '', regex=True)
          .str.lower()
    )
    return df


def load_data():
    """Charge les données depuis le CSV et MongoDB"""
    df_csv = pd.read_csv(csv_path)
    normage_nom_colonne(df_csv)
    mongo_data = list(coll.find({}, {"_id": 0}))
    df_mongo = pd.DataFrame(mongo_data)
    normage_nom_colonne(df_mongo)
    return df_csv, df_mongo


# ========================
# Tests d’intégrité
# ========================

results = {}

def test_row_count():
    """Vérifie qu'il n'y a pas de perte de lignes"""
    print("\n--- Test : Nombre de lignes ---")
    df_csv, df_mongo = load_data()
    if len(df_csv) != len(df_mongo):
        diff = abs(len(df_csv) - len(df_mongo))
        print(f"Nombre de lignes différent : CSV={len(df_csv)} vs MongoDB={len(df_mongo)} (écart : {diff})")
        results["test_row_count"] = False
    else:
        print("Même nombre de lignes.")
        results["test_row_count"] = True


def test_columns_match():
    """Vérifie que les colonnes sont identiques (en ignorant _id et la casse)"""
    print("\n--- Test : Correspondance des colonnes ---")
    df_csv, df_mongo = load_data()
    csv_cols = set(col.lower() for col in df_csv.columns)
    mongo_cols = set(col.lower() for col in df_mongo.columns)
    mongo_cols.discard("_id")

    if csv_cols != mongo_cols:
        diff_csv = csv_cols - mongo_cols
        diff_mongo = mongo_cols - csv_cols
        print("Colonnes différentes :")
        if diff_csv:
            print(f"  - Présentes uniquement dans le CSV : {sorted(diff_csv)}")
        if diff_mongo:
            print(f"  - Présentes uniquement dans MongoDB : {sorted(diff_mongo)}")
        results["test_columns_match"] = False
    else:
        print("Colonnes identiques (casse ignorée).")
        results["test_columns_match"] = True


def test_field_values():
    """Vérifie que les valeurs des champs sont équivalentes"""
    print("\n--- Test : Correspondance des valeurs ---")
    df_csv, df_mongo = load_data()

    # Harmoniser les colonnes communes uniquement
    common_cols = list(set(df_csv.columns) & set(df_mongo.columns))
    df_csv = df_csv[common_cols]
    df_mongo = df_mongo[common_cols]

    df_csv_sorted = df_csv.sort_values(by=common_cols).reset_index(drop=True)
    df_mongo_sorted = df_mongo.sort_values(by=common_cols).reset_index(drop=True)

    # Aligner les tailles si besoin (pour éviter crash si nombre de lignes diffère)
    min_len = min(len(df_csv_sorted), len(df_mongo_sorted))
    df_csv_sorted = df_csv_sorted.head(min_len)
    df_mongo_sorted = df_mongo_sorted.head(min_len)

    comparison = df_csv_sorted.compare(df_mongo_sorted)
    if not comparison.empty:
        print(f"{len(comparison)} différences trouvées :")
        print(comparison.head(10))  # affiche un extrait des différences
        results["test_field_values"] = False
    else:
        print("Données identiques.")
        results["test_field_values"] = True


# ========================
# Exécution globale
# ========================

if __name__ == "__main__":
    print("\n=== Vérification de l’intégrité des données ===")

    test_row_count()
    test_columns_match()
    test_field_values()

    print("\n=== Résumé des tests ===")
    for k, v in results.items():
        status = "Réussi" if v else "Échoué"
        print(f"{k} : {status}")


