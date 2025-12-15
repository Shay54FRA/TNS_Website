from app import db # Importer la base de donnée créée dans le app.py

class Autorisations(db.Model):
    idIntervenant = db.Column(db.Serial, db.ForeignKey(intervenants.id), nullable=False)
    idProjet = db.Column(db.Serial, db.ForeignKey(projets.id), nullable=False)
    