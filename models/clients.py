from app import db # Importer la base de donnée créée dans le app.py

class Clients(db.Model):
    id = db.Column(db.Integer, nullable=False, primary_key=True)
    nom = db.Column(db.String(60))
    prenom = db.Column(db.String(60))
    email = db.Column(db.String(120))
    tel = db.Column(db.String(10))
    entreprise = db.Column(db.String(40))
