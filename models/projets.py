from database import db
from datetime import datetime

class Projets(db.Model):
    id = db.Column(db.Integer, nullable = False, unique = True, primary_key = True)
    titre = db.Column(db.String(80), nullable = False)
    descript = db.Column(db.String(1000))
    commanditaire = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable = False)
    chefDeProjet = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    dateDebut = db.Column(db.DateTime, default = datetime.utcnow, nullable=False)
    dateFin = db.Column(db.DateTime)
    autorisations = db.relationship('Autorisations', backref='projets', lazy=True)
    jalons = db.relationship('Jalons', backref='projets', lazy=True)