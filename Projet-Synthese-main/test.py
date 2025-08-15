# test.py
import os, sys, traceback
print("[TEST] Script démarré")
print("[TEST] Python =", sys.executable)
print("[TEST] CWD =", os.getcwd())

try:
    from app_sqlalchemy import app
    print("[TEST] app_sqlalchemy importé OK")
except Exception as e:
    print("[ERREUR] Import app_sqlalchemy a échoué:", e)
    traceback.print_exc()
    sys.exit(1)

try:
    from app_models import db, Utilisateur, Evenement, Inscription
    print("[TEST] app_models importés OK")
except Exception as e:
    print("[ERREUR] Import app_models a échoué:", e)
    traceback.print_exc()
    sys.exit(1)

with app.app_context():
# Test connexion
    db.session.execute(db.text("SELECT 1"))
    print("[TEST] Connexion MySQL + SQLAlchemy OK ✅")

# Créer un organisateur (ou récupérer s'il existe)
email = "organisateur@test.local"
u = Utilisateur.query.filter_by(email=email).first()
if not u:
    u = Utilisateur(nom="Doe", prenom="John", email=email,
    mot_de_passe="test123", categorie_compte="organisateur")
    db.session.add(u); db.session.commit()
    print(f"[TEST] Utilisateur CRÉÉ: id={u.id_user} email={u.email}")
else:
    print(f"[TEST] Utilisateur DÉJÀ PRÉSENT: id={u.id_user} email={u.email}")

# Créer un événement
e = Evenement(titre="Conférence IA", id_org=u.id_user, statut="Disponible")
db.session.add(e); db.session.commit()
print(f"[TEST] Événement créé: id={e.id_event} titre={e.titre}")

# Inscription
ins = Inscription(utilisateur=u.id_user, evenement=e.id_event)
db.session.add(ins); db.session.commit()
print(f"[TEST] Inscription créée: id={ins.id_inscription}")

print("[TEST] Terminé ✓")