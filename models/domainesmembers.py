from database import db

class DomainesMembers(db.Model):
    idMember = db.Column(db.Integer, db.ForeignKey('members.id'), primary_key = True, nullable=False)
    domaine = db.Column(db.String(30), primary_key = True, nullable = False)
    niveau = db.Column(db.Integer, primary_key = True, nullable = False)