from database import db # Importer la base de donnée créée dans le database.py

class DocsIntervenants(db.Model):
    id = db.Column(db.Integer, nullable=False, primary_key=True)
    idIntervenant = db.Column(db.Integer, db.ForeignKey('intervenants.id'), nullable=False, primary_key=True)
    dateAjout = db.Column(db.Date)
    titre = db.Column(db.String(60))
    document = db.Column(db.String(60), nullable=False)
    intervenant = db.relationship('Intervenants', backref='documents', lazy=True, cascade="all, delete-orphan")
