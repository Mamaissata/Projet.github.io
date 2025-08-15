import pymysql

print('tentative de connexion...')
conn = pymysql.connect(
    host="localhost",
    user="root",
    password="Projets.",
    database="events"
    )
print('connexion reussion')
conn.close()
#!/usr/bin/env python3
"""
Script de test pour vérifier la connexion MySQL et l'enregistrement des utilisateurs
"""
from app import app, db, Utilisateur
from datetime import datetime

def test_mysql_connection():
    print("🔍 Test de connexion MySQL...")
    
    with app.app_context():
        try:
            # Test de connexion
            result = db.session.execute(db.text("SELECT VERSION();"))
            version = result.fetchone()[0]
            print(f"✅ Connexion MySQL réussie - Version: {version}")
            
            # Vérifier les tables
            result = db.session.execute(db.text("SHOW TABLES;"))
            tables = [row[0] for row in result]
            print(f"✅ Tables trouvées : {tables}")
            
            # Test d'insertion directe
            print("\n🧪 Test d'insertion d'un utilisateur...")
            
            # Supprimer l'utilisateur test s'il existe
            existing_user = Utilisateur.query.filter_by(email="test@gmail.com").first()
            if existing_user:
                db.session.delete(existing_user)
                db.session.commit()
                print("🗑️ Utilisateur test existant supprimé")
            
            # Créer un nouvel utilisateur
            test_user = Utilisateur(
                nom="Test",
                prenom="User",
                email="test@example.com",
                mot_de_passe="password123",
                categorie_compte="participant"
            )
            
            db.session.add(test_user)
            db.session.commit()
            print("✅ Utilisateur test créé avec succès!")
            
            # Vérifier l'insertion
            user_check = Utilisateur.query.filter_by(email="test@example.com").first()
            if user_check:
                print(f"✅ Utilisateur trouvé: {user_check.nom} {user_check.prenom} ({user_check.email})")
                print(f"   ID: {user_check.id_user}, Catégorie: {user_check.categorie_compte}")
            else:
                print("❌ Utilisateur non trouvé après insertion")
            
            # Compter tous les utilisateurs
            total_users = Utilisateur.query.count()
            print(f"📊 Total utilisateurs dans la base: {total_users}")
            
        except Exception as e:
            print(f"❌ Erreur: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_mysql_connection()