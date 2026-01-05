from database import db # Importer la base de donnée créée dans le database.py

class DocsProjets(db.Model):
    id = db.Column(db.Integer, nullable=False, primary_key=True)
    idProjet = db.Column(db.Integer, db.ForeignKey('projets.id'), nullable=False, primary_key=True)
    dateAjout = db.Column(db.Date)
    titre = db.Column(db.String(60))
    document = db.Column(db.String(100), nullable=False)
    projet = db.relationship('Projets', backref='documents', lazy=True, cascade="all, delete-orphan")