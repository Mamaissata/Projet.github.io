#!/usr/bin/env python3
"""
Script pour réinitialiser le mot de passe d'un utilisateur
"""
print("🔧 DÉMARRAGE DU SCRIPT DE RÉINITIALISATION")
print("=" * 60)

try:
    print("📦 Import des modules...")
    import mysql.connector
    import bcrypt
    print("✅ Modules importés avec succès")
except Exception as e:
    print(f"❌ Erreur d'import: {e}")
    exit(1)

def reset_user_password(email, new_password):
    """Réinitialise le mot de passe d'un utilisateur"""
    print(f"🔧 Réinitialisation du mot de passe pour: {email}")
    
    try:
        print("🔗 Connexion à MySQL...")
        # Connexion directe à MySQL
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Projets.',
            database='events'
        )
        print("✅ Connexion réussie")
        
        cursor = conn.cursor()
        
        # Vérifier si l'utilisateur existe
        print("🔍 Recherche de l'utilisateur...")
        cursor.execute("SELECT id_user, nom, prenom FROM utilisateur WHERE email = %s", (email.lower(),))
        user = cursor.fetchone()
        
        if not user:
            print("❌ Utilisateur non trouvé")
            return False
        
        id_user, nom, prenom = user
        print(f"✅ Utilisateur trouvé: {nom} {prenom} (ID: {id_user})")
        
        # Hacher le nouveau mot de passe
        print("🔐 Hachage du nouveau mot de passe...")
        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        print(f"🔐 Nouveau mot de passe haché: {hashed_password}")
        
        # Mettre à jour le mot de passe
        print("💾 Mise à jour en base...")
        cursor.execute("UPDATE utilisateur SET mot_de_passe = %s WHERE id_user = %s", (hashed_password, id_user))
        conn.commit()
        
        print("✅ Mot de passe mis à jour avec succès!")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

def list_users():
    """Liste tous les utilisateurs"""
    print("👥 Liste des utilisateurs disponibles:")
    print("="*60)
    
    try:
        print("🔗 Connexion à MySQL pour lister les utilisateurs...")
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Projets.',
            database='events'
        )
        print("✅ Connexion réussie")
        
        cursor = conn.cursor()
        cursor.execute("SELECT id_user, nom, prenom, email, categorie_compte FROM utilisateur ORDER BY id_user")
        users = cursor.fetchall()
        
        print(f"📊 {len(users)} utilisateurs trouvés:")
        print("-" * 60)
        for user in users:
            id_user, nom, prenom, email, categorie = user
            print(f"  {id_user}. {nom} {prenom} ({email}) - {categorie}")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    try:
        print("🔧 Script de réinitialisation de mot de passe")
        print("="*50)
        
        # Lister les utilisateurs disponibles
        list_users()
        
        print("\n" + "="*50)
        email = input("📧 Email de l'utilisateur à modifier: ").strip()
        if not email:
            print("❌ Email requis")
            exit()
        
        new_password = input("🔑 Nouveau mot de passe: ").strip()
        if not new_password:
            print("❌ Mot de passe requis")
            exit()
        
        print(f"\n⚠️  Vous allez réinitialiser le mot de passe pour: {email}")
        print(f"🔑 Nouveau mot de passe: {new_password}")
        
        confirm = input("Confirmer? (oui/non): ").strip().lower()
        if confirm in ['oui', 'o', 'yes', 'y']:
            success = reset_user_password(email, new_password)
            if success:
                print(f"\n🎉 SUCCÈS! Vous pouvez maintenant vous connecter avec:")
                print(f"   📧 Email: {email}")
                print(f"   🔑 Mot de passe: {new_password}")
                print(f"\n💡 Testez la connexion sur votre application!")
            else:
                print("❌ Échec de la réinitialisation")
        else:
            print("❌ Opération annulée")
            
    except KeyboardInterrupt:
        print("\n❌ Opération interrompue par l'utilisateur")
    except Exception as e:
        print(f"❌ Erreur générale: {e}")
        import traceback
        traceback.print_exc()

print("\n🏁 Fin du script")