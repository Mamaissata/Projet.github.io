#!/usr/bin/env python3
print("DEBUT DU SCRIPT")
print("===============")

try:
    print("1. Import mysql.connector...")
    import mysql.connector
    print("   OK")
    
    print("2. Import bcrypt...")
    import bcrypt
    print("   OK")
    
    print("3. Connexion MySQL...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='Projets.',
        database='events'
    )
    print("   OK")
    
    print("4. Creation curseur...")
    cursor = conn.cursor()
    print("   OK")
    
    print("5. Nouveau mot de passe...")
    email = "maudeC@gmail.com"
    new_password = "test123"
    print(f"   Email: {email}")
    print(f"   Password: {new_password}")
    
    print("6. Generation hash...")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(new_password.encode('utf-8'), salt)
    hashed_str = hashed.decode('utf-8')
    print(f"   Hash: {hashed_str[:30]}...")
    
    print("7. Update base...")
    cursor.execute("UPDATE utilisateur SET mot_de_passe = %s WHERE email = %s", (hashed_str, email))
    conn.commit()
    print("   OK")
    
    print("8. Test verification...")
    cursor.execute("SELECT mot_de_passe FROM utilisateur WHERE email = %s", (email,))
    stored = cursor.fetchone()[0]
    test = bcrypt.checkpw(new_password.encode('utf-8'), stored.encode('utf-8'))
    print(f"   Test: {test}")
    
    if test:
        print("\nSUCCES!")
        print(f"Email: {email}")
        print(f"Password: {new_password}")
    else:
        print("\nECHEC!")
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"ERREUR: {e}")
    import traceback
    traceback.print_exc()

print("\nFIN DU SCRIPT")