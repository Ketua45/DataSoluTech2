#!/usr/bin/env python
# coding: utf-8

from pymongo import MongoClient
import os


# Connexion initiale au serveur MongoDB (adresse réseau)
client = MongoClient("mongodb://admin:admin@mongo:27017/admin?authSource=admin")

try:
    info = client.admin.command("ping")
    print("Connexion réussie :", info)
except Exception as e:
    print("Erreur de connexion :", e)

status = client.admin.command("serverStatus")
print("Uptime (sec):", status["uptime"])

# -- Création des rôles et des utilisateurs pour la base donnees_medicales --
db_admin = client["admin"]

# Crée un rôle qui s'appuie sur root (pour administration globale)
try:
    db_admin.command("createRole", "userAdminAnyDB",
                     privileges=[],
                     roles=[{"role": "root", "db": "admin"}])
    print("Role userAdminAnyDB créé (ou déjà existant).")
except Exception as e:
    print("createRole userAdminAnyDB:", e)

# Travail sur la base donnees_medicales
db = client["donnees_medicales"]

# Rôle dbOwner pour la base spécifique
try:
    db.command("createRole", "OneDBadmin",
               privileges=[],
               roles=[{"role": "dbOwner", "db": "donnees_medicales"}])
    print("Role OneDBadmin créé (ou déjà existant).")
except Exception as e:
    print("createRole OneDBadmin:", e)

# Rôle readWrite
try:
    db.command("createRole", "editorRole",
               privileges=[],
               roles=[{"role": "readWrite", "db": "donnees_medicales"}])
    print("Role editorRole créé (ou déjà existant).")
except Exception as e:
    print("createRole editorRole:", e)

# Rôle read
try:
    db.command("createRole", "readerRole",
               privileges=[],
               roles=[{"role": "read", "db": "donnees_medicales"}])
    print("Role readerRole créé (ou déjà existant).")
except Exception as e:
    print("createRole readerRole:", e)

# ---- MOTS DE PASSE CODÉS (changer avant usage réel) ----
admin_mdp = os.getenv("ADMIN_MDP", "").strip()       # mot de passe pour adminUser/adminUserMed
editeur_mdp = os.getenv("EDITEUR_MDP", "").strip()   # mot de passe pour editorUser
lecteur_mdp = os.getenv("LECTEUR_MDP", "").strip()   # mot de passe pour readerUser

# Création des users sur la base donnees_medicales (et admin)
try:
    # user administrateur global
    db.command("createUser", "adminUser",
               pwd=admin_mdp,
               roles=[{"role": "userAdminAnyDB", "db": "admin"}])
    print("adminUser créé.")
except Exception as e:
    print("createUser adminUser:", e)

try:
    # user administrateur pour la base donnees_medicales
    db.command("createUser", "adminUserMed",
               pwd=admin_mdp,
               roles=[{"role": "OneDBadmin", "db": "donnees_medicales"}])
    print("adminUserMed créé.")
except Exception as e:
    print("createUser adminUserMed:", e)

try:
    db.command("createUser", "editorUser",
               pwd=editeur_mdp,
               roles=[{"role": "editorRole", "db": "donnees_medicales"}])
    print("editorUser créé.")
except Exception as e:
    print("createUser editorUser:", e)

try:
    db.command("createUser", "readerUser",
               pwd=lecteur_mdp,
               roles=[{"role": "readerRole", "db": "donnees_medicales"}])
    print("readerUser créé.")
except Exception as e:
    print("createUser readerUser:", e)

# Test de connexion avec un utilisateur reader (mot de passe codé)
try:
    client_reader = MongoClient("mongodb://readerUser:lecteur@localhost:27017/?authSource=donnees_medicales")
    db_reader = client_reader["donnees_medicales"]
    print("Connexion avec readerUser réussie. Collections:", db_reader.list_collection_names())
except Exception as e:
    print("Erreur connexion readerUser:", e)

# Affiche les privilèges authentifiés (si possible)
try:
    info = db_reader.command("connectionStatus", showPrivileges=True)
    for p in info.get("authInfo", {}).get("authenticatedUserPrivileges", []):
        print(p)
except Exception as e:
    print("Impossible d'afficher les privilèges:", e)

# Note : créer aussi un superadmin 'superadmin' avec role root si nécessaire (exemple en commentaire)
# db.createUser({ user: "superadmin", pwd: "MotDePasseTrèsFort!", roles: [{role: "root", db: "admin"}] })
