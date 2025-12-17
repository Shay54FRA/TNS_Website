from app import db

class Specialisations(db.Model):
    id = db.Column(db.Integer, nullable=False)
    domaine = db.Column(db.String(30))