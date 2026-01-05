from database import db # Importer la base de donnée créée dans le app.py

class Intervenants(db.Model):
    id = db.Column(db.Integer, nullable=False, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False)
    mdp = db.Column(db.String(128), nullable=False)
    nom = db.Column(db.String(60))
    prenom = db.Column(db.String(60))
    email = db.Column(db.String(120))
    disponible = db.Column(db.Boolean)
    autorisations = db.relationship('Autorisations', backref='intervenant', lazy=True, cascade="all, delete-orphan")
    specialisations = db.relationship('Specialisations', backref='intervenant', lazy=True, cascade="all, delete-orphan")
    documents = db.relationship('DocsIntervenants', backref='intervenant', lazy=True, cascade="all, delete-orphan")