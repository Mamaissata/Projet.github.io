#!/usr/bin/env python3
"""
Test direct de la base de données sans passer par l'app Flask
"""
import mysql.connector
import bcrypt

def test_direct_connection():
    print("🔍 Test de connexion directe à MySQL...")
    
    try:
        # Connexion directe à MySQL
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Projets.',
            database='events'
        )
        
        print("✅ Connexion MySQL réussie")
        
        cursor = conn.cursor()
        
        # Lister les tables
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"📋 Tables: {[table[0] for table in tables]}")
        
        # Compter les utilisateurs
        cursor.execute("SELECT COUNT(*) FROM utilisateur")
        count = cursor.fetchone()[0]
        print(f"👥 Nombre d'utilisateurs: {count}")
        
        if count > 0:
            # Récupérer tous les utilisateurs
            cursor.execute("SELECT id_user, nom, prenom, email, mot_de_passe, categorie_compte FROM utilisateur")
            users = cursor.fetchall()
            
            print("\n" + "="*80)
            for user in users:
                id_user, nom, prenom, email, mot_de_passe, categorie = user
                print(f"\n👤 UTILISATEUR:")
                print(f"   ID: {id_user}")
                print(f"   Nom: {nom} {prenom}")
                print(f"   Email: '{email}'")
                print(f"   Catégorie: {categorie}")
                print(f"   Mot de passe: '{mot_de_passe}'")
                print(f"   Longueur MDP: {len(mot_de_passe)} caractères")
                
                # Analyser le type de mot de passe
                if mot_de_passe.startswith('$2b$'):
                    print("   🔐 Type: Haché avec bcrypt")
                    
                    # Test avec quelques mots de passe courants
                    test_passwords = ['password', '123456', 'admin', 'test', prenom.lower(), nom.lower()]
                    
                    print("   🧪 Test avec mots de passe courants:")
                    for test_pwd in test_passwords:
                        try:
                            match = bcrypt.checkpw(test_pwd.encode('utf-8'), mot_de_passe.encode('utf-8'))
                            if match:
                                print(f"   ✅ TROUVÉ! Mot de passe: '{test_pwd}'")
                                break
                        except Exception as e:
                            print(f"   ❌ Erreur test '{test_pwd}': {e}")
                    else:
                        print("   ❓ Aucun mot de passe courant ne correspond")
                        
                elif mot_de_passe.startswith('$'):
                    print("   🔐 Type: Haché (autre algorithme)")
                else:
                    print("   📝 Type: Texte brut")
                
                print("-" * 60)
        
        cursor.close()
        conn.close()
        
    except mysql.connector.Error as e:
        print(f"❌ Erreur MySQL: {e}")
    except Exception as e:
        print(f"❌ Erreur générale: {e}")
        import traceback
        traceback.print_exc()

def test_specific_password(email, password):
    """Test de connexion pour un utilisateur spécifique"""
    print(f"\n🧪 Test de connexion pour: {email}")
    
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Projets.',
            database='events'
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT nom, prenom, mot_de_passe FROM utilisateur WHERE email = %s", (email.lower(),))
        user = cursor.fetchone()
        
        if not user:
            print("❌ Utilisateur non trouvé")
            return False
        
        nom, prenom, mot_de_passe = user
        print(f"✅ Utilisateur trouvé: {nom} {prenom}")
        print(f"🔑 Mot de passe en base: '{mot_de_passe}'")
        print(f"🔑 Mot de passe testé: '{password}'")
        
        if mot_de_passe.startswith('$2b$'):
            print("🔐 Vérification bcrypt...")
            try:
                match = bcrypt.checkpw(password.encode('utf-8'), mot_de_passe.encode('utf-8'))
                print(f"🔍 Résultat bcrypt: {match}")
                return match
            except Exception as e:
                print(f"❌ Erreur bcrypt: {e}")
                return False
        else:
            print("📝 Comparaison directe...")
            match = mot_de_passe == password
            print(f"🔍 Résultat direct: {match}")
            return match
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Test direct de la base de données...")
    test_direct_connection()
    
    # Test interactif
    print("\n" + "="*80)
    print("🧪 TEST INTERACTIF")
    email = input("📧 Entrez l'email à tester (ou ENTER pour passer): ").strip()
    if email:
        password = input("🔑 Entrez le mot de passe à tester: ").strip()
        if password:
            result = test_specific_password(email, password)
            if result:
                print("✅ CONNEXION RÉUSSIE!")
            else:
                print("❌ CONNEXION ÉCHOUÉE!")