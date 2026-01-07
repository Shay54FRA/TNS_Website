from database import db # Importer la base de donnée créée dans le app.py

class Members(db.Model):
    id = db.Column(db.Integer, nullable=False, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False)
    mdp = db.Column(db.String(128), nullable=False)
    nom = db.Column(db.String(60))
    prenom = db.Column(db.String(60))
    email = db.Column(db.String(120))
    tel = db.Column(db.String(10))
    statut = db.Column(db.String(20))
    projets = db.relationship('Projets', backref='chefDeProj', lazy=True)
    jalons = db.relationship('Jalons', backref='member', lazy=True)
    documents = db.relationship('Documents', backref='member', lazy=True, cascade="all, delete-orphan")
    specialisations = db.relationship("DomainesMembers", backref='member', lazy=True, cascade ="all, delete-orphan")
    note = db.Column(db.Text, nullable=True)
 #modif

