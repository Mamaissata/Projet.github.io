#!/usr/bin/env python3
"""
Script de diagnostic pour analyser les utilisateurs existants
"""
import sys
import os

# Ajouter le répertoire courant au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app import app, db, Utilisateur
    print("✅ Import réussi")
except ImportError as e:
    print(f"❌ Erreur d'import: {e}")
    sys.exit(1)

import bcrypt

def diagnose_users():
    print("🔍 Diagnostic des utilisateurs existants...")
    print(f"📁 Répertoire de travail: {os.getcwd()}")
    
    with app.app_context():
        try:
            print("🔗 Connexion à la base de données...")
            
            # Récupérer tous les utilisateurs
            users = Utilisateur.query.all()
            print(f"📊 Total utilisateurs trouvés: {len(users)}")
            
            if not users:
                print("❌ Aucun utilisateur trouvé")
                
                # Vérifier si les tables existent
                try:
                    result = db.session.execute(db.text("SHOW TABLES;"))
                    tables = [row[0] for row in result]
                    print(f"📋 Tables dans la base: {tables}")
                    
                    if 'utilisateur' in tables:
                        result = db.session.execute(db.text("SELECT COUNT(*) FROM utilisateur;"))
                        count = result.fetchone()[0]
                        print(f"📊 Nombre d'enregistrements dans utilisateur: {count}")
                except Exception as e:
                    print(f"❌ Erreur vérification tables: {e}")
                
                return
            
            print("\n" + "="*80)
            for i, user in enumerate(users, 1):
                print(f"\n👤 UTILISATEUR {i}:")
                print(f"   ID: {user.id_user}")
                print(f"   Nom: {user.nom} {user.prenom}")
                print(f"   Email: '{user.email}'")
                print(f"   Catégorie: {user.categorie_compte}")
                print(f"   Mot de passe: '{user.mot_de_passe}'")
                print(f"   Longueur MDP: {len(user.mot_de_passe)} caractères")
                
                # Analyser le type de mot de passe
                if user.mot_de_passe.startswith('$2b$'):
                    print("   🔐 Type: Haché avec bcrypt")
                    
                    # Test avec quelques mots de passe courants
                    test_passwords = ['password', '123456', 'admin', 'test', user.prenom.lower(), user.nom.lower()]
                    
                    print("   🧪 Test avec mots de passe courants:")
                    for test_pwd in test_passwords:
                        try:
                            match = bcrypt.checkpw(test_pwd.encode('utf-8'), user.mot_de_passe.encode('utf-8'))
                            if match:
                                print(f"   ✅ TROUVÉ! Mot de passe: '{test_pwd}'")
                                break
                        except Exception as e:
                            print(f"   ❌ Erreur test '{test_pwd}': {e}")
                    else:
                        print("   ❓ Aucun mot de passe courant ne correspond")
                        
                elif user.mot_de_passe.startswith('$'):
                    print("   🔐 Type: Haché (autre algorithme)")
                else:
                    print("   📝 Type: Texte brut")
                
                print("-" * 60)
            
            print("\n🔧 RECOMMANDATIONS:")
            print("1. Notez le mot de passe qui fonctionne pour chaque utilisateur")
            print("2. Ou créez un script pour réinitialiser les mots de passe")
            print("3. Ou utilisez la fonction de récupération de mot de passe")
            
        except Exception as e:
            print(f"❌ Erreur: {e}")
            import traceback
            traceback.print_exc()

def test_specific_user(email, password):
    """Test de connexion pour un utilisateur spécifique"""
    print(f"\n🧪 Test de connexion pour: {email}")
    
    with app.app_context():
        try:
            user = Utilisateur.query.filter_by(email=email.lower()).first()
            
            if not user:
                print("❌ Utilisateur non trouvé")
                return False
            
            print(f"✅ Utilisateur trouvé: {user.nom} {user.prenom}")
            print(f"🔑 Mot de passe en base: '{user.mot_de_passe}'")
            print(f"🔑 Mot de passe testé: '{password}'")
            
            if user.mot_de_passe.startswith('$2b$'):
                print("🔐 Vérification bcrypt...")
                try:
                    match = bcrypt.checkpw(password.encode('utf-8'), user.mot_de_passe.encode('utf-8'))
                    print(f"🔍 Résultat bcrypt: {match}")
                    return match
                except Exception as e:
                    print(f"❌ Erreur bcrypt: {e}")
                    return False
            else:
                print("📝 Comparaison directe...")
                match = user.mot_de_passe == password
                print(f"🔍 Résultat direct: {match}")
                return match
                
        except Exception as e:
            print(f"❌ Erreur: {e}")
            return False

if __name__ == "__main__":
    print("🚀 Lancement du diagnostic...")
    diagnose_users()
    
    # Test interactif
    print("\n" + "="*80)
    print("🧪 TEST INTERACTIF")
    email = input("📧 Entrez l'email à tester (ou ENTER pour passer): ").strip()
    if email:
        password = input("🔑 Entrez le mot de passe à tester: ").strip()
        if password:
            result = test_specific_user(email, password)
            if result:
                print("✅ CONNEXION RÉUSSIE!")
            else:
                print("❌ CONNEXION ÉCHOUÉE!")