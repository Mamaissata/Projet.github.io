from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Enum as SAEnum, Numeric, Date, DateTime, ForeignKey, Index, text
from sqlalchemy.orm import relationship

db = SQLAlchemy() # init via db.init_app(app) dans app.py

# ------------------ Tables ------------------

class Utilisateur(db.Model):
    __tablename__ = "utilisateur"

    id_user = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)
    date_naissance = db.Column(Date, nullable=True)
    adresse = db.Column(db.String(255), nullable=True)
    telephone = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(150), nullable=False, unique=True, index=True)
    mot_de_passe = db.Column(db.String(255), nullable=False)
    categorie_compte = db.Column(
        SAEnum('administrateur', 'organisateur', 'participant', name='categorie_compte'),
        nullable=False
    )
    centres_interet = db.Column(db.Text, nullable=True)

    # Relations
    evenements_organises = relationship("Evenement", back_populates="organisateur")
    inscriptions = relationship("Inscription", back_populates="utilisateur_ref")


class Evenement(db.Model):
    __tablename__ = "evenement"

    id_event = db.Column(db.Integer, primary_key=True, autoincrement=True)
    titre = db.Column(db.String(100), nullable=False)
    prix = db.Column(Numeric(10, 2), nullable=True)
    nombre_places = db.Column(db.Integer, nullable=True)
    date_debut = db.Column(Date, nullable=True)
    date_fin = db.Column(Date, nullable=True)
    lieu = db.Column(db.String(100), nullable=True)
    description = db.Column(db.Text, nullable=True)
    statut = db.Column(SAEnum('Disponible', 'Complet', name='statut_evenement'), default='Disponible')
    id_org = db.Column(db.Integer, ForeignKey("utilisateur.id_user"), nullable=True)
    photo = db.Column(db.String(255), nullable=True)

    # Relations
    organisateur = relationship("Utilisateur", back_populates="evenements_organises")
    inscriptions = relationship("Inscription", back_populates="evenement_ref")


class Inscription(db.Model):
    __tablename__ = "inscription"

    id_inscription = db.Column(db.Integer, primary_key=True, autoincrement=True)
    utilisateur = db.Column(db.Integer, ForeignKey("utilisateur.id_user"), nullable=True)
    evenement = db.Column(db.Integer, ForeignKey("evenement.id_event"), nullable=True)
    date_inscription = db.Column(DateTime, server_default=text("CURRENT_TIMESTAMP"), nullable=True)

    # Relations
    utilisateur_ref = relationship("Utilisateur", back_populates="inscriptions")
    evenement_ref = relationship("Evenement", back_populates="inscriptions")
    paiements = relationship("Paiement", back_populates="inscription_ref")
    billets = relationship("Billet", back_populates="inscription_ref")


class Paiement(db.Model):
    __tablename__ = "paiement"

    id_paiement = db.Column(db.Integer, primary_key=True, autoincrement=True)
    inscription = db.Column(db.Integer, nullable=True) # champ libre existant dans ta BD
    montant = db.Column(Numeric(10, 2), nullable=True)
    date_paiement = db.Column(DateTime, server_default=text("CURRENT_TIMESTAMP"), nullable=True)
    statut = db.Column(db.String(50), nullable=True)
    id_inscription = db.Column(db.Integer, ForeignKey("inscription.id_inscription"), nullable=True)

    # Relations
    inscription_ref = relationship("Inscription", back_populates="paiements")


class Billet(db.Model):
    __tablename__ = "billet"

    id_billet = db.Column(db.Integer, primary_key=True, autoincrement=True)
    inscription = db.Column(db.Integer, nullable=True) # champ libre existant dans ta BD
    qr_code = db.Column(db.String(255), nullable=True)
    fichier_pdf = db.Column(db.String(255), nullable=True)
    id_inscription = db.Column(db.Integer, ForeignKey("inscription.id_inscription"), nullable=True)

    # Relations
    inscription_ref = relationship("Inscription", back_populates="billets")


# ------------------ Index (optionnels) ------------------
Index("idx_utilisateur_email", Utilisateur.email)
Index("idx_utilisateur_nom", Utilisateur.nom)
Index("idx_evenement_titre", Evenement.titre)
Index("idx_inscription_utilisateur", Inscription.utilisateur)
Index("idx_inscription_evenement", Inscription.evenement)
Index("idx_inscription_paiement", Paiement.inscription)