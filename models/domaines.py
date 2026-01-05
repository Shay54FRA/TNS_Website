from database import db

class Domaines(db.Model):
    idProjet = db.Column(db.Integer, db.ForeignKey('projets.id'), primary_key = True, nullable=False)
    domaine = db.Column(db.String(30), primary_key = True)
    niveau = db.Column(db.Integer, primary_key = True, nullable = False)