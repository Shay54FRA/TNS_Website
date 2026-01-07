from database import db

class Specialisations(db.Model):
    # 'id' ici est l'ID de l'intervenant
    id = db.Column(db.Integer, db.ForeignKey('intervenants.id'), primary_key=True, nullable=False)
    # En mettant primary_key=True sur domaine aussi, on autorise plusieurs domaines pour un même ID
    domaine = db.Column(db.String(30), primary_key=True, nullable=False)
    niveau = db.Column(db.Integer, nullable=False)