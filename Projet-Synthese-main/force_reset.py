#!/usr/bin/env python3
"""
Script de réinitialisation forcée du mot de passe
"""
print("🔧 RÉINITIALISATION FORCÉE DU MOT DE PASSE")
print("=" * 50)

try:
    import mysql.connector
    import bcrypt
    print("✅ Modules importés")
    
    # Connexion directe
    print("🔗 Connexion à MySQL...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='Projets.',
        database='events'
    )
    print("✅ Connexion réussie")
    
    cursor = conn.cursor()
    
    # Email et nouveau mot de passe
    email = "maudeC@gmail.com"
    new_password = "test123"
    
    print(f"👤 Utilisateur: {email}")
    print(f"🔑 Nouveau mot de passe: {new_password}")
    
    # Vérifier que l'utilisateur existe
    cursor.execute("SELECT id_user, nom, prenom FROM utilisateur WHERE email = %s", (email,))
    user = cursor.fetchone()
    
    if not user:
        print("❌ Utilisateur non trouvé")
        exit()
    
    id_user, nom, prenom = user
    print(f"✅ Utilisateur trouvé: {nom} {prenom} (ID: {id_user})")
    
    # Générer le nouveau hash
    print("🔐 Génération du nouveau hash...")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(new_password.encode('utf-8'), salt)
    hashed_str = hashed.decode('utf-8')
    
    print(f"🔐 Nouveau hash: {hashed_str[:30]}...")
    
    # Mettre à jour en base
    print("💾 Mise à jour en base...")
    cursor.execute("UPDATE utilisateur SET mot_de_passe = %s WHERE id_user = %s", (hashed_str, id_user))
    conn.commit()
    print("✅ Mise à jour réussie!")
    
    # Vérification immédiate
    print("🧪 Vérification immédiate...")
    cursor.execute("SELECT mot_de_passe FROM utilisateur WHERE id_user = %s", (id_user,))
    stored_hash = cursor.fetchone()[0]
    
    # Test du mot de passe
    test_result = bcrypt.checkpw(new_password.encode('utf-8'), stored_hash.encode('utf-8'))
    print(f"🔍 Test de vérification: {test_result}")
    
    if test_result:
        print("\n🎉 SUCCÈS! Mot de passe réinitialisé avec succès!")
        print(f"📧 Email: {email}")
        print(f"🔑 Mot de passe: {new_password}")
        print("\n💡 Essayez maintenant de vous connecter sur l'application!")
    else:
        print("❌ Erreur lors de la vérification")
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"❌ Erreur: {e}")
    import traceback
    traceback.print_exc()

print("\n🏁 FIN DU SCRIPT")