#!/usr/bin/env python3
"""
Script de test simple pour diagnostiquer les utilisateurs
"""

print("🚀 Démarrage du script de test...")

try:
    print("📦 Import des modules...")
    import mysql.connector
    print("✅ mysql.connector importé")
    
    import bcrypt
    print("✅ bcrypt importé")
    
    print("🔗 Tentative de connexion à MySQL...")
    
    # Connexion à MySQL
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='Projets.',
        database='events'
    )
    print("✅ Connexion MySQL réussie!")
    
    cursor = conn.cursor()
    
    # Test simple
    print("🧪 Test de requête...")
    cursor.execute("SELECT VERSION()")
    version = cursor.fetchone()
    print(f"✅ Version MySQL: {version[0]}")
    
    # Lister les tables
    print("📋 Récupération des tables...")
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    print(f"✅ Tables trouvées: {[table[0] for table in tables]}")
    
    # Compter les utilisateurs
    print("👥 Comptage des utilisateurs...")
    cursor.execute("SELECT COUNT(*) FROM utilisateur")
    count = cursor.fetchone()[0]
    print(f"✅ Nombre d'utilisateurs: {count}")
    
    if count > 0:
        print("📝 Récupération des utilisateurs...")
        cursor.execute("SELECT id_user, nom, prenom, email, mot_de_passe FROM utilisateur LIMIT 5")
        users = cursor.fetchall()
        
        print(f"✅ {len(users)} utilisateurs récupérés")
        print("\n" + "="*80)
        
        for i, user in enumerate(users, 1):
            id_user, nom, prenom, email, mot_de_passe = user
            print(f"\n👤 UTILISATEUR {i}:")
            print(f"   ID: {id_user}")
            print(f"   Nom: {nom} {prenom}")
            print(f"   Email: {email}")
            print(f"   Mot de passe: {mot_de_passe}")
            print(f"   Longueur: {len(mot_de_passe)} caractères")
            
            if mot_de_passe.startswith('$2b$'):
                print("   🔐 Type: Haché avec bcrypt")
                
                # Test avec des mots de passe courants
                test_passwords = ['password', '123456', 'admin', 'test', prenom.lower()]
                print("   🧪 Test de mots de passe courants:")
                
                for test_pwd in test_passwords:
                    try:
                        result = bcrypt.checkpw(test_pwd.encode('utf-8'), mot_de_passe.encode('utf-8'))
                        print(f"      '{test_pwd}': {'✅ MATCH!' if result else '❌'}")
                        if result:
                            print(f"   🎉 MOT DE PASSE TROUVÉ: '{test_pwd}'")
                            break
                    except Exception as e:
                        print(f"      '{test_pwd}': ❌ Erreur - {e}")
            else:
                print("   📝 Type: Texte brut ou autre hachage")
            
            print("-" * 60)
    
    cursor.close()
    conn.close()
    print("\n✅ Script terminé avec succès!")
    
except ImportError as e:
    print(f"❌ Erreur d'import: {e}")
    print("💡 Installez les dépendances: pip install mysql-connector-python bcrypt")
    
except mysql.connector.Error as e:
    print(f"❌ Erreur MySQL: {e}")
    print("💡 Vérifiez que MySQL est démarré et que les identifiants sont corrects")
    
except Exception as e:
    print(f"❌ Erreur générale: {e}")
    import traceback
    print("📋 Détails de l'erreur:")
    traceback.print_exc()

print("\n🏁 Fin du script")