# app_sqlalchemy.py — robuste et sans imports circulaires
import os
import sys
import traceback
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

#DB_URI_DEFAULT = "mysql+pymysql://root:Projets.@127.0.0.1:3306/events?charset=utf8mb4"
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "SQLALCHEMY_DATABASE_URI",
    "mysql+pymysql://root:Projets.@127.0.0.1:3306/events?charset=utf8mb4")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
# app.config["SQLALCHEMY_ECHO"] = True # décommente pour voir les SQL

try:
    # on importe db depuis app_models (nouveau nom), PAS depuis un autre endroit
    from app_models import db
except Exception as e:
    print("[BOOT][ERREUR] Import db depuis app_models a échoué :", e)
    traceback.print_exc()
    sys.exit(1)

try:
    db.init_app(app)
except Exception as e:
    print("[BOOT][ERREUR] db.init_app(app) a échoué :", e)
    traceback.print_exc()
    sys.exit(1)

# On importe les modèles APRES init_app
try:
    with app.app_context():
        from app_models import Utilisateur, Evenement, Inscription, Paiement, Billet
        print("[BOOT] Modèles importés depuis :", __file__)
except Exception as e:
    print("[BOOT][ERREUR] Import des modèles a échoué :", e)
    traceback.print_exc()
    sys.exit(1)

#@app.route("/")
#def index():
 #   return "Connexion SQLAlchemy + MySQL : OK ✅"

#if __name__ == "__main__":
 #   app.run(debug=True)
  #  print("[BOOT] SQLALCHEMY_DATABASE_URI =", app.config["SQLALCHEMY_DATABASE_URI"])
#try:
 #   with app.app_context():
  #      db.session.execute(db.text("SELECT 1"))
   #     print("[BOOT] Test de connexion : OK ✅")
    #    db.create_all() # crée seulement ce qui manque
     #   print("[BOOT] create_all() : OK")
#except Exception as e:
 #   print("[BOOT][ERREUR] Problème de connexion ou de schéma :", e)
  #  traceback.print_exc()
#sys.exit(1)

#if __name__ == "__main__":
    