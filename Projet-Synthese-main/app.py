from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
from app_models import db, Utilisateur, Evenement, Inscription, Paiement, Billet
from datetime import datetime, timedelta
from uuid import uuid4
from io import BytesIO
from flask import send_file
from collections import Counter
import io, base64
import qrcode
import re
import bcrypt
# --- Normalisation des roles ---
def normalize_role(role: str) -> str:
    r = (role or "").strip().lower()
    if r in {"administrateur", "admin", "administrator"}:
        return "administrateur"
    if r in {"organisateur", "organizer", "organisatrice"}:
        return "organisateur"
    if r in {"participant", "participant", "participante"}:
        return "participant"

def role_redirect_endpoint(role: str) -> str:
    r = normalize_role(role)
    if r == "administrateur":
        return "dashboard_admin"
    if r == "organisateur":
        return "dashboard_organizer"
    if r == "participant":
        return "dashboard_participant"
    return "dashboard_participant"  # ✅ fallback





# Petit "cache" en mÃ©moire pour les Ã©vÃ©nements
EVENTS = {}  # EVENTS[code] = {...}
# Petit stockage en mÃ©moire pour les billets crÃ©Ã©s (dÃ©mo)
TICKETS = {}
COMMENTS = []  # optionnel: liste de commentaires

def make_qr_base64(text: str) -> str:
    """Retourne une data-URI PNG base64 pour un QR code du texte donnÃ©."""
    img = qrcode.make(text)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    b64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    return f"data:image/png;base64,{b64}"

def create_ticket_for_event(event, owner_name=""):
    """CrÃ©e un billet pour l'Ã©vÃ©nement donnÃ© et le stocke dans TICKETS."""
    ticket_id = str(uuid4())[:8].upper()
    ticket = {
        "id": ticket_id,
        "titre": event.get("titre", "Ã‰vÃ©nement"),
        "debut": event.get("date_debut", ""),
        "fin": event.get("date_fin", ""),
        "statut": "Valide",
        "prix": event.get("prix", 0),
        "owner": owner_name,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    TICKETS[ticket_id] = ticket
    return ticket

app = Flask(__name__)

# Configuration MySQL
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Projets.@localhost/events'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'ma_clÃ©_secrÃ¨te_pour_la_session'

db.init_app(app)

# CrÃ©er les tables MySQL au dÃ©marrage
with app.app_context():
    try:
        db.create_all()
        print("âœ… Tables MySQL crÃ©Ã©es/vÃ©rifiÃ©es dans la base 'events'")
        
        # VÃ©rifier les tables crÃ©Ã©es
        result = db.session.execute(db.text("SHOW TABLES;"))
        tables = [row[0] for row in result]
        print(f"âœ… Tables dans la base 'events' : {tables}")
        
        # Test de connexion
        result = db.session.execute(db.text("SELECT VERSION();"))
        version = result.fetchone()[0]
        print(f"âœ… MySQL Version: {version}")
        
    except Exception as e:
        print(f"âŒ Erreur lors de la création des tables : {e}")
        import traceback
        traceback.print_exc()

@app.route('/')
def home():
    # RÃ©cupÃ©rer les Ã©vÃ©nements depuis la base de donnÃ©es
    events = []
    try:
        evenements_db = Evenement.query.filter_by(statut='Disponible').limit(6).all()
        for ev in evenements_db:
            events.append({
                "id": ev.id_event,
                "title": ev.titre,
                "date": ev.date_debut.strftime("%Y-%m-%d") if ev.date_debut else "Date Ã  dÃ©finir",
                "description": ev.description or "Description Ã  venir",
                "prix": float(ev.prix) if ev.prix else 0,
                "lieu": ev.lieu or "Lieu Ã  dÃ©finir"
            })
    except Exception as e:
        print(f"âŒ Erreur lors de la rÃ©cupÃ©ration des Ã©vÃ©nements : {e}")
        # Ã‰vÃ©nements par dÃ©faut en cas d'erreur
        events = [
            {"title": "ConfÃ©rence IA", "date": "2025-07-20", "description": "ConfÃ©rence sur l'IA"},
            {"title": "Salon Tech", "date": "2025-08-05", "description": "Technologies de demain"}
        ]
    
    return render_template('home.html', events=events, current_year=datetime.now().year)

@app.route('/login', methods=['GET', 'POST'])
def login():
     # âœ… si dÃ©jÃ  connectÃ©, on envoie direct au bon dashboard
    if request.method == 'GET' and session.get('user_id'):
        endpoint = role_redirect_endpoint(session.get('user_type'))
        return redirect(url_for(endpoint))
    
    if request.method == 'POST':
        print("ðŸ” Tentative de connexion...")
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        
        print(f"ðŸ“§ Email reÃ§u: '{email}'")
        print(f"ðŸ”‘ Mot de passe reÃ§u: '{password}'")
        
        if not email or not password:
            flash('Email et mot de passe requis.', 'error')
            return render_template('login.html')
        
        try:
            print("ðŸ” Recherche de l'utilisateur dans la base...")
            user = Utilisateur.query.filter_by(email=email).first()
            
            if user:
                print(f"âœ… Utilisateur trouvÃ©: {user.nom} {user.prenom}")
                print(f"ðŸ”‘ Mot de passe en base: '{user.mot_de_passe}'")
                print(f"ðŸ”‘ Mot de passe saisi: '{password}'")
                
                # VÃ©rifier si le mot de passe est hachÃ© (commence par $2b$)
                if user.mot_de_passe.startswith('$2b$'):
                    print("ðŸ” Mot de passe hachÃ© dÃ©tectÃ©, utilisation de bcrypt")
                    try:
                        password_match = bcrypt.checkpw(password.encode('utf-8'), user.mot_de_passe.encode('utf-8'))
                    except Exception as bcrypt_error:
                        print(f"âŒ Erreur bcrypt: {bcrypt_error}")
                        password_match = False
                    print(f"ðŸ” VÃ©rification bcrypt: {password_match}")
                else:
                    print("ðŸ“ Mot de passe en texte brut")
                    password_match = user.mot_de_passe == password
                    print(f"ðŸ” Comparaison directe: {password_match}")
            else:
                print("âŒ Aucun utilisateur trouvÃ© avec cet email")
                password_match = False
            
            if user and password_match:
                print("âœ… Connexion rÃ©ussie!")
                # >>> SuccÃ¨s connexion
                session.clear()
                session['user_id']   = user.id_user         # garde tes champs actuels
                session['user']      = user.prenom
                session['email']     = user.email
                session['user_type'] = normalize_role(user.categorie_compte)  # âœ… normalisÃ©

                print(f"âœ… Session pour: {session['user']} ({session['user_type']})")
                flash('Connexion rÃ©ussie !', 'success')

                # Redirection directe selon le rÃ´le
                endpoint = role_redirect_endpoint(session['user_type'])
                return redirect(url_for(endpoint))



                # Redirection par rÃ´le
                #endpoint = role_redirect_endpoint(session['user_type'])
                #next_url = request.args.get("next")
                #if next_url and next_url.startswith("/"):
                 #   return redirect(next_url)
                #return redirect(url_for(endpoint))

            else:
                print("âŒ Ã‰chec de la connexion")
                if user:
                    print(f"âŒ Mot de passe incorrect pour {user.email}")
                else:
                    print(f"âŒ Utilisateur non trouvÃ©: {email}")
                flash('Email ou mot de passe incorrect.', 'error')
        except Exception as e:
            print(f"âŒ Erreur login: {e}")
            import traceback
            traceback.print_exc()
            flash('Erreur de connexion.', 'error')
    
    return render_template('login.html', current_year=datetime.now().year)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        print("ðŸ” DÃ©but de l'enregistrement...")
        nom = request.form.get("nom", "").strip()
        prenom = request.form.get("prenom", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        categorie = normalize_role(categorie)  # âœ… normalise la valeur avant de la stocker
        date_naissance_str = request.form.get("date_naissance")
        adresse = request.form.get("adresse")
        telephone = request.form.get("telephone")
        centres_interet = request.form.get("centres_interet")

        print(f"ðŸ“ DonnÃ©es reÃ§ues: {nom} {prenom} ({email}) - {categorie}")

        # Validations de base
        if not nom or not prenom or not email or not password:
            flash("Nom, prÃ©nom, email et mot de passe sont requis.", "error")
            return render_template("register.html", current_year=datetime.now().year)

        if categorie not in ("administrateur", "organisateur", "participant"):
            flash("CatÃ©gorie de compte invalide.", "error")
            return render_template("register.html", current_year=datetime.now().year)

        # Convertir date si fournie
        date_naissance = None
        if date_naissance_str:
            try:
                date_naissance = datetime.strptime(date_naissance_str, "%Y-%m-%d").date()
            except ValueError:
                flash("Format de date de naissance invalide (YYYY-MM-DD).", "error")
                return render_template("register.html", current_year=datetime.now().year)

        # Ã‰viter les doublons d'email
        existing_user = Utilisateur.query.filter_by(email=email).first()
        if existing_user:
            print(f"âŒ Email dÃ©jÃ  existant: {email}")
            flash("Un compte existe dÃ©jÃ  avec cet email.", "error")
            return render_template("register.html", current_year=datetime.now().year)

        # CrÃ©er l'utilisateur
        print("ðŸ”¨ CrÃ©ation de l'utilisateur...")
        
        # Hacher le mot de passe avec bcrypt
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        print(f"ðŸ” Mot de passe hachÃ©: {hashed_password}")
        
        u = Utilisateur(
            nom=nom,
            prenom=prenom,
            email=email,
            mot_de_passe=hashed_password,
            categorie_compte=categorie,
            date_naissance=date_naissance,
            adresse=adresse,
            telephone=telephone,
            centres_interet=centres_interet,
        )
        
        try:
            db.session.add(u)
            print("âœ… Utilisateur ajoutÃ© Ã  la session")
            
            db.session.commit()
            print("âœ… Commit rÃ©ussi!")
            
            # VÃ©rifier que l'utilisateur a Ã©tÃ© crÃ©Ã©
            created_user = Utilisateur.query.filter_by(email=email).first()
            if created_user:
                print(f"âœ… Utilisateur crÃ©Ã© avec ID: {created_user.id_user}")
            else:
                print("âŒ Utilisateur non trouvÃ© aprÃ¨s crÃ©ation")
            
            flash("Compte crÃ©Ã© avec succÃ¨s âœ…", "success")
            
            # Connecter l'utilisateur directement
            session['user_id'] = u.id_user
            session['user'] = u.prenom
            session['user_type'] = normalize_role(u.categorie_compte)
            session['email'] = u.email
            
            return redirect(url_for('home'))
            
        except IntegrityError as e:
            db.session.rollback()
            print(f"âŒ Erreur IntegrityError: {e}")
            flash("Un compte existe dÃ©jÃ  avec cet email.", "error")
            return render_template("register.html", current_year=datetime.now().year)
        except Exception as e:
            db.session.rollback()
            print(f"âŒ Erreur gÃ©nÃ©rale: {e}")
            import traceback
            traceback.print_exc()
            flash(f"Erreur d'enregistrement : {e}", "error")
            return render_template("register.html", current_year=datetime.now().year)
    
    # Cas GET - afficher le formulaire
    return render_template("register.html", current_year=datetime.now().year)

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Veuillez vous connecter.', 'error')
        return redirect(url_for('login'))
    endpoint = role_redirect_endpoint(session.get('user_type'))
    return redirect(url_for(endpoint))

@app.route('/dashboard/organizer')
def dashboard_organizer():
    if 'user_id' not in session or normalize_role(session.get('user_type')) != 'organisateur':
        return redirect(url_for('login'))

    #if 'user_id' not in session or normalize_role(session.get('user_type')) != 'organisateur':
     #   return redirect(url_for('login'))
    
    try:
        user_id = session['user_id']
        mes_evenements = Evenement.query.filter_by(id_org=user_id).all()
        
        # Statistiques
        total_evenements = len(mes_evenements)
        total_inscriptions = 0
        total_revenus = 0
        
        for event in mes_evenements:
            inscriptions_count = Inscription.query.filter_by(evenement=event.id_event).count()
            total_inscriptions += inscriptions_count
            if event.prix:
                total_revenus += float(event.prix) * inscriptions_count
        
        return render_template('dashboard_organizer.html',
                             mes_evenements=mes_evenements,
                             total_evenements=total_evenements,
                             total_inscriptions=total_inscriptions,
                             total_revenus=total_revenus,
                             current_year=datetime.now().year)
    except Exception as e:
        print(f"âŒ Erreur dashboard: {e}")
        flash('Erreur lors du chargement du dashboard.', 'error')
        return redirect(url_for('home'))

@app.route('/dashboard/participant')
def dashboard_participant():
    if 'user_id' not in session or normalize_role(session.get('user_type')) != 'participant':
        return redirect(url_for('login'))

    
    #if 'user_id' not in session or normalize_role(session.get('user_type')) != 'participant':
     #   return redirect(url_for('login'))
    
    try:
        # RÃ©cupÃ©rer les Ã©vÃ©nements disponibles pour les participants
        evenements_disponibles = Evenement.query.filter_by(statut='Disponible').all()
        
        # RÃ©cupÃ©rer les inscriptions du participant
        mes_inscriptions = Inscription.query.filter_by(utilisateur=session['user_id']).all()
        mes_evenements = []
        for inscription in mes_inscriptions:
            event = Evenement.query.get(inscription.evenement)
            if event:
                mes_evenements.append(event)
        
        return render_template('dashboard_participant.html', 
                             evenements_disponibles=evenements_disponibles,
                             mes_evenements=mes_evenements,
                             current_year=datetime.now().year)
    except Exception as e:
        print(f"âŒ Erreur dashboard participant: {e}")
        flash('Erreur lors du chargement du dashboard.', 'error')
        return redirect(url_for('home'))

@app.route('/dashboard/admin')
def dashboard_admin():
    if 'user_id' not in session or normalize_role(session.get('user_type')) != 'administrateur':
        flash('AccÃ¨s rÃ©servÃ© aux administrateurs.', 'error')
        return redirect(url_for('dashboard'))

    #if 'user_id' not in session or normalize_role(session.get('user_type')) != 'administrateur':
     #   flash('AccÃ¨s rÃ©servÃ© aux administrateurs.', 'error')
      #  return redirect(url_for('dashboard'))
    
    try:
        print("ðŸ”§ Chargement du dashboard admin...")
        # Statistiques gÃ©nÃ©rales pour l'admin
        total_utilisateurs = Utilisateur.query.count()
        total_evenements = Evenement.query.count()
        total_inscriptions = Inscription.query.count()
        print(f"ðŸ“Š Stats: {total_utilisateurs} users, {total_evenements} events, {total_inscriptions} inscriptions")
        
        # Derniers utilisateurs
        derniers_utilisateurs = Utilisateur.query.order_by(Utilisateur.id_user.desc()).limit(5).all()
        
        # Derniers Ã©vÃ©nements
        derniers_evenements = Evenement.query.order_by(Evenement.id_event.desc()).limit(5).all()
        
        # Statistiques par catÃ©gorie d'utilisateur
        stats_utilisateurs = {
            'administrateur': Utilisateur.query.filter_by(categorie_compte='administrateur').count(),
            'organisateur': Utilisateur.query.filter_by(categorie_compte='organisateur').count(),
            'participant': Utilisateur.query.filter_by(categorie_compte='participant').count()
        }
        
        # Ã‰vÃ©nements par statut
        stats_evenements = {
            'disponible': Evenement.query.filter_by(statut='Disponible').count(),
            'complet': Evenement.query.filter_by(statut='Complet').count()
        }
        
        print("âœ… DonnÃ©es rÃ©cupÃ©rÃ©es, rendu du template...")
        return render_template('dashboard_admin.html',
                             total_utilisateurs=total_utilisateurs,
                             total_evenements=total_evenements,
                             total_inscriptions=total_inscriptions,
                             derniers_utilisateurs=derniers_utilisateurs,
                             derniers_evenements=derniers_evenements,
                             stats_utilisateurs=stats_utilisateurs,
                             stats_evenements=stats_evenements,
                             current_year=datetime.now().year)
    except Exception as e:
        print(f"âŒ Erreur dashboard admin: {e}")
        import traceback
        traceback.print_exc()
        flash('Erreur lors du chargement du dashboard.', 'error')
        return redirect(url_for('home'))

# Routes pour les pages de navigation originales
@app.route('/evenements')
def evenements():
    """Page des Ã©vÃ©nements avec votre navbar originale"""
    try:
        # RÃ©cupÃ©rer tous les Ã©vÃ©nements disponibles
        events = Evenement.query.filter_by(statut='Disponible').all()
        return render_template('evenements.html', events=events, current_year=datetime.now().year)
    except Exception as e:
        print(f"âŒ Erreur Ã©vÃ©nements: {e}")
        flash('Erreur lors du chargement des Ã©vÃ©nements.', 'error')
        return redirect(url_for('home'))
    
@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/terms')
def terms():
    return render_template('terms.html')


@app.route('/billets')
def billets():
    """Page des billets avec votre navbar originale"""
    return render_template('billets.html', current_year=datetime.now().year)

@app.route('/sales_code')
def sales_code():
    """Page de vente avec votre navbar originale"""
    return render_template('sales_code.html', current_year=datetime.now().year)

@app.route('/recommandation')
def recommandation():
    """Page de recommandation IA avec votre navbar originale"""
    return render_template('recommandation.html', current_year=datetime.now().year)

# Routes admin avec votre design
@app.route('/admin/users')
def admin_users():
    """Gestion des utilisateurs (admin seulement)"""
    if 'user_id' not in session or session.get('user_type') != 'administrateur':
        flash('AccÃ¨s rÃ©servÃ© aux administrateurs.', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        page = request.args.get('page', 1, type=int)
        search = request.args.get('search', '', type=str)
        category = request.args.get('category', 'all', type=str)
        
        query = Utilisateur.query
        
        if search:
            query = query.filter(
                (Utilisateur.nom.contains(search)) |
                (Utilisateur.prenom.contains(search)) |
                (Utilisateur.email.contains(search))
            )
        
        if category != 'all':
            query = query.filter_by(categorie_compte=category)
        
        users = query.paginate(page=page, per_page=20, error_out=False)
        
        return render_template('admin_users.html', users=users, search=search, category=category, current_year=datetime.now().year)
    except Exception as e:
        print(f"âŒ Erreur admin users: {e}")
        flash('Erreur lors du chargement des utilisateurs.', 'error')
        return redirect(url_for('dashboard_admin'))

@app.route('/admin/events')
def admin_events():
    """Gestion des Ã©vÃ©nements (admin seulement)"""
    if 'user_id' not in session or session.get('user_type') != 'administrateur':
        flash('AccÃ¨s rÃ©servÃ© aux administrateurs.', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        page = request.args.get('page', 1, type=int)
        search = request.args.get('search', '', type=str)
        status = request.args.get('status', 'all', type=str)
        
        query = Evenement.query
        
        if search:
            query = query.filter(
                (Evenement.titre.contains(search)) |
                (Evenement.description.contains(search)) |
                (Evenement.lieu.contains(search))
            )
        
        if status != 'all':
            query = query.filter_by(statut=status)
        
        events = query.paginate(page=page, per_page=20, error_out=False)
        
        # Ajouter le nombre d'inscriptions pour chaque Ã©vÃ©nement
        for event in events.items:
            event.inscriptions_count = Inscription.query.filter_by(evenement=event.id_event).count()
        
        return render_template('admin_events.html', events=events, search=search, status=status, current_year=datetime.now().year)
    except Exception as e:
        print(f"âŒ Erreur admin events: {e}")
        flash('Erreur lors du chargement des Ã©vÃ©nements.', 'error')
        return redirect(url_for('dashboard_admin'))

@app.route('/create_event', methods=['GET', 'POST'])
def create_event():
    if 'user_id' not in session or session.get('user_type') != 'organisateur':
        flash('AccÃ¨s rÃ©servÃ© aux organisateurs.', 'error')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            titre = request.form.get('titre', '').strip()
            prix_str = request.form.get('prix', '').strip()
            nb_places_str = request.form.get('nb_places', '').strip()
            date_debut_str = request.form.get('date_debut', '').strip()
            date_fin_str = request.form.get('date_fin', '').strip()
            lieu = request.form.get('lieu', '').strip()
            description = request.form.get('description', '').strip()
            statut = request.form.get('statut', 'Disponible')
            
            if not titre:
                flash('Le titre est requis.', 'error')
                return render_template('create_event.html', current_year=datetime.now().year)
            
            # Conversion des donnÃ©es
            prix = float(prix_str) if prix_str else None
            nb_places = int(nb_places_str) if nb_places_str else None
            
            date_debut = None
            if date_debut_str:
                date_debut = datetime.strptime(date_debut_str, '%Y-%m-%d').date()
            
            date_fin = None
            if date_fin_str:
                date_fin = datetime.strptime(date_fin_str, '%Y-%m-%d').date()
            
            # CrÃ©er l'Ã©vÃ©nement
            event = Evenement(
                titre=titre,
                prix=prix,
                nombre_places=nb_places,
                date_debut=date_debut,
                date_fin=date_fin,
                lieu=lieu,
                description=description,
                statut=statut,
                id_org=session['user_id']
            )
            
            db.session.add(event)
            db.session.commit()
            
            flash('Ã‰vÃ©nement crÃ©Ã© avec succÃ¨s !', 'success')
            return redirect(url_for('dashboard_organizer'))
            
        except ValueError as e:
            flash('Erreur dans les donnÃ©es saisies.', 'error')
        except Exception as e:
            db.session.rollback()
            print(f"âŒ Erreur crÃ©ation Ã©vÃ©nement: {e}")
            flash('Erreur lors de la crÃ©ation de l\'Ã©vÃ©nement.', 'error')
    
    return render_template('create_event.html', current_year=datetime.now().year)

@app.route('/inscription/<int:event_id>')
def inscription_event(event_id):
    """Inscription Ã  un Ã©vÃ©nement"""
    if 'user_id' not in session:
        flash('Veuillez vous connecter pour vous inscrire.', 'error')
        return redirect(url_for('login'))
    
    try:
        event = Evenement.query.get_or_404(event_id)
        
        # VÃ©rifier si dÃ©jÃ  inscrit
        existing = Inscription.query.filter_by(
            utilisateur=session['user_id'],
            evenement=event_id
        ).first()
        
        if existing:
            flash('Vous Ãªtes dÃ©jÃ  inscrit Ã  cet Ã©vÃ©nement.', 'error')
            return redirect(url_for('evenements'))
        
        # CrÃ©er l'inscription
        inscription = Inscription(
            utilisateur=session['user_id'],
            evenement=event_id,
            date_inscription=datetime.now()
        )
        
        db.session.add(inscription)
        db.session.commit()
        
        # CrÃ©er un billet
        ticket = create_ticket_for_event({
            "titre": event.titre,
            "date_debut": event.date_debut.strftime('%Y-%m-%d') if event.date_debut else "",
            "date_fin": event.date_fin.strftime('%Y-%m-%d') if event.date_fin else "",
            "prix": float(event.prix) if event.prix else 0
        }, session.get('user', ''))
        
        flash(f'Inscription rÃ©ussie ! Votre code de billet : {ticket["id"]}', 'success')
        return redirect(url_for('billets'))
        
    except Exception as e:
        db.session.rollback()
        print(f"âŒ Erreur inscription: {e}")
        flash('Erreur lors de l\'inscription.', 'error')
        return redirect(url_for('evenements'))

@app.route('/logout')
def logout():
    session.clear()
    flash('DÃ©connexion rÃ©ussie.', 'success')
    return redirect(url_for('home'))

# Routes pour les pages statiques
@app.route('/about')
def about():
    return render_template('about.html', current_year=datetime.now().year)

#@app.route('/terms')
#def terms():
 #   return render_template('terms.html', current_year=datetime.now().year)

#@app.route('/privacy')
#def privacy():
 #   return render_template('privacy.html', current_year=datetime.now().year)

@app.route('/forgot_password')
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        cursor.execute("SELECT * FROM organisateurs WHERE email=%s", (email,))
        user = cursor.fetchone()
        if user:
            return redirect(url_for('reset_password', email=email))
        else:
            return "Email non trouvÃ©."
    return render_template('forgot_password.html')
     
@app.route('/reset_password', methods=['GET', 'POST'])
def reset_password():
    email = request.args.get('email') or request.form.get('email')
    if request.method == 'POST':
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']

        if new_password != confirm_password:
            return "Les mots de passe ne correspondent pas."

        cursor.execute("UPDATE organisateurs SET mot_de_passe=%s WHERE email=%s", (new_password, email))
        conn.commit()
        return redirect(url_for('login'))
        

    return render_template('reset_password.html', email=email)

# Routes supplÃ©mentaires pour les fonctionnalitÃ©s manquantes
@app.route('/event_list')
def event_list():
    """Liste des Ã©vÃ©nements pour l'utilisateur connectÃ©"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_type = session.get('user_type')
    
    if user_type == 'organisateur':
        # Ã‰vÃ©nements crÃ©Ã©s par l'organisateur
        events = Evenement.query.filter_by(id_org=session['user_id']).all()
    else:
        # Tous les Ã©vÃ©nements disponibles
        events = Evenement.query.filter_by(statut='Disponible').all()
    
    return render_template('event_list.html', events=events, user_type=user_type, current_year=datetime.now().year)

@app.route('/ticket_lookup', methods=['GET', 'POST'])
def ticket_lookup():
    """Recherche de billet"""
    if request.method == 'POST':
        ticket_code = request.form.get('ticket_code', '').strip().upper()
        
        if ticket_code in TICKETS:
            ticket = TICKETS[ticket_code]
            flash(f'Billet trouvÃ© : {ticket["titre"]}', 'success')
            return render_template('ticket_lookup.html', ticket=ticket, current_year=datetime.now().year)
        else:
            flash('Code de billet non trouvÃ©.', 'error')
    
    return render_template('ticket_lookup.html', current_year=datetime.now().year)

@app.route('/comments_form', methods=['GET', 'POST'])
def comments_form():
    """Formulaire de commentaires"""
    if request.method == 'POST':
        event_code = request.form.get('event_code', '').strip()
        satisfaction = request.form.get('satisfaction', '5')
        q1 = request.form.get('q1', '').strip()
        q2 = request.form.get('q2', '').strip()
        
        # Stocker le commentaire
        comment = {
            'event': event_code,
            'satisfaction': int(satisfaction),
            'q1': q1,
            'q2': q2,
            'auteur': session.get('user', 'Anonyme'),
            'date': datetime.now().strftime('%d/%m/%Y %H:%M')
        }
        COMMENTS.append(comment)
        
        flash('Commentaire envoyÃ© avec succÃ¨s !', 'success')
        return redirect(url_for('comments_form'))
    
    return render_template('comments_form.html', current_year=datetime.now().year)

@app.route('/comments_admin')
def comments_admin():
    """Gestion des commentaires (admin/organisateur)"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('comments_admin.html', comments=COMMENTS, current_year=datetime.now().year)

@app.route('/recommender', methods=['GET', 'POST'])
def recommender():
    """SystÃ¨me de recommandation IA"""
    if request.method == 'POST':
        preferences = request.form.get('preferences', '').strip()
        
        if preferences:
            flash('Vos prÃ©fÃ©rences ont Ã©tÃ© enregistrÃ©es !', 'success')
            return render_template('recommender.html', 
                                 confirmation=True, 
                                 prefs_text=preferences,
                                 current_year=datetime.now().year)
    
    return render_template('recommender.html', current_year=datetime.now().year)

@app.route('/admin/inscriptions')
def admin_inscriptions():
    """Gestion des inscriptions (admin seulement)"""
    if 'user_id' not in session or session.get('user_type') != 'administrateur':
        flash('AccÃ¨s rÃ©servÃ© aux administrateurs.', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        page = request.args.get('page', 1, type=int)
        
        # RÃ©cupÃ©rer les inscriptions avec les informations utilisateur et Ã©vÃ©nement
        inscriptions_query = db.session.query(Inscription, Utilisateur, Evenement)\
            .join(Utilisateur, Inscription.utilisateur == Utilisateur.id_user)\
            .join(Evenement, Inscription.evenement == Evenement.id_event)\
            .order_by(Inscription.date_inscription.desc())
        
        inscriptions = inscriptions_query.paginate(page=page, per_page=20, error_out=False)
        
        return render_template('admin_inscriptions.html', inscriptions=inscriptions, current_year=datetime.now().year)
    except Exception as e:
        print(f"âŒ Erreur admin inscriptions: {e}")
        flash('Erreur lors du chargement des inscriptions.', 'error')
        return redirect(url_for('dashboard_admin'))
    
    from flask import current_app

@app.context_processor
def inject_utilities():
    from datetime import datetime
    def endpoint_exists(name: str) -> bool:
        try:
            return name in current_app.view_functions
        except Exception:
            return False
    return {
        "endpoint_exists": endpoint_exists,
        "current_year": datetime.now().year,
    }
@app.route('/debug/session')
def debug_session():
    return {
        "user_id": session.get("user_id"),
        "user": session.get("user"),
        "user_type_raw": session.get("user_type"),
        "user_type_norm": normalize_role(session.get("user_type")),
        "redirect_to": role_redirect_endpoint(session.get("user_type")),
    }


if __name__ == '__main__':
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)