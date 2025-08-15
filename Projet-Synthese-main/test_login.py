#!/usr/bin/env python3
"""
Script simple pour tester la connexion
"""
print("🧪 DÉMARRAGE DU TEST DE CONNEXION")
print("=" * 50)

try:
    print("📦 Import des modules...")
    import mysql.connector
    import bcrypt
    print("✅ Modules importés avec succès")
    
    def test_login_simple(email, password):
        """Test de connexion simple"""
        print(f"\n🔍 Test pour: {email}")
        print(f"🔑 Mot de passe: {password}")
        
        try:
            print("🔗 Connexion MySQL...")
            conn = mysql.connector.connect(
                host='localhost',
                user='root',
                password='Projets.',
                database='events'
            )
            print("✅ Connexion OK")
            
            cursor = conn.cursor()
            print("🔍 Recherche utilisateur...")
            cursor.execute("SELECT nom, prenom, mot_de_passe FROM utilisateur WHERE email = %s", (email.lower(),))
            user = cursor.fetchone()
            
            if not user:
                print("❌ Utilisateur non trouvé")
                return False
            
            nom, prenom, mot_de_passe_db = user
            print(f"✅ Utilisateur: {nom} {prenom}")
            print(f"🔐 Hash en base: {mot_de_passe_db[:20]}...")
            
            # Test bcrypt
            print("🧪 Test bcrypt...")
            result = bcrypt.checkpw(password.encode('utf-8'), mot_de_passe_db.encode('utf-8'))
            print(f"🔍 Résultat: {result}")
            
            cursor.close()
            conn.close()
            return result
            
        except Exception as e:
            print(f"❌ Erreur: {e}")
            return False
    
    # Test automatique avec les utilisateurs connus
    print("\n🧪 TEST AUTOMATIQUE")
    print("-" * 30)
    
    # Testez avec l'utilisateur que vous avez modifié
    # Remplacez par l'email et le mot de passe que vous avez définis
    test_email = "maudeC@gmail.com"  # Changez si nécessaire
    test_password = "test123"         # Nouveau mot de passe
    
    print(f"Test avec: {test_email} / {test_password}")
    result = test_login_simple(test_email, test_password)
    
    if result:
        print("\n🎉 SUCCÈS! La connexion fonctionne!")
        print("💡 Essayez maintenant sur votre application web")
    else:
        print("\n❌ ÉCHEC! Vérifiez l'email et le mot de passe")
    
    # Test interactif
    print("\n" + "="*50)
    print("🧪 TEST INTERACTIF (optionnel)")
    try:
        email = input("📧 Email (ou ENTER pour passer): ").strip()
        if email:
            password = input("🔑 Mot de passe: ").strip()
            if password:
                result2 = test_login_simple(email, password)
                if result2:
                    print("✅ CONNEXION RÉUSSIE!")
                else:
                    print("❌ CONNEXION ÉCHOUÉE!")
    except:
        print("Test interactif ignoré")
        
except Exception as e:
    print(f"❌ Erreur générale: {e}")
    import traceback
    traceback.print_exc()

print("\n🏁 FIN DU TEST")