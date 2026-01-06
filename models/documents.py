from database import db # Importer la base de donnée créée dans le database.py

class Documents(db.Model):
    id = db.Column(db.Integer, nullable=False, primary_key=True)
    idProjet = db.Column(db.Integer, db.ForeignKey('projets.id'), nullable=True)
    idMembre = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=True)
    idIntervenant = db.Column(db.Integer, db.ForeignKey('intervenants.id'), nullable=True)
    idClient = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=True)

    dateAjout = db.Column(db.Date)
    titre = db.Column(db.String(60))
    lien = db.Column(db.String(200), nullable=False)