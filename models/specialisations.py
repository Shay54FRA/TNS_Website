from database import db

class Specialisations(db.Model):
    id = db.Column(db.Integer, db.ForeignKey('intervenants.id'), primary_key = True, nullable=False)
    niveau = db.Column(db.Integer, default=1, server_default='1')
    domaine = db.Column(db.String(30), primary_key = True)