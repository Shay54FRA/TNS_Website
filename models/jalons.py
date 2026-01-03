from database import db

class Jalons(db.Model):
    id = db.Column(db.Integer, nullable=False, primary_key = True)
    titre = db.Column(db.String(40), nullable=False)
    descript = db.Column(db.String(251))
    validation = db.Column(db.Boolean)
    idProjet = db.Column(db.Integer, db.ForeignKey('projets.id'), nullable=False, primary_key = True)
    idCreateur = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)