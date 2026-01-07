from database import db # Importer la base de donnée créée dans le app.py

class Clients(db.Model):
    id = db.Column(db.Integer, nullable=False, primary_key=True)
    nom = db.Column(db.String(60))
    prenom = db.Column(db.String(60))
    email = db.Column(db.String(120))
    tel = db.Column(db.String(10))
    entreprise = db.Column(db.String(40))
    projets = db.relationship('Projets', backref='client', lazy=True, cascade="all, delete-orphan")
    documents = db.relationship('Documents', backref='client', lazy=True, cascade="all, delete-orphan")
