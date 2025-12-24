from extensions import db # Importer la base de donnée créée dans le app.py

class Autorisations(db.Model):
    idIntervenant = db.Column(db.Integer, db.ForeignKey('intervenants.id'), nullable=False, primary_key = True)
    idProjet = db.Column(db.Integer, db.ForeignKey('projets.id'), nullable=False, primary_key = True)
    