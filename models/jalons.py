from database import db
from datetime import date

class Jalons(db.Model):
    id = db.Column(db.Integer, nullable=False, primary_key = True)
    idInterne = db.Column(db.Integer, nullable=False)
    titre = db.Column(db.String(40), nullable=False)
    descript = db.Column(db.String(251))
    validation = db.Column(db.Boolean, default = False)
    dateCreation = db.Column(db.Date, default = date.today, nullable=False)
    echeance = db.Column(db.Date, default = date.today, nullable=False)
    idProjet = db.Column(db.Integer, db.ForeignKey('projets.id'), nullable=False)
    idCreateur = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)