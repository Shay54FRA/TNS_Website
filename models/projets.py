from database import db
from datetime import date

class Projets(db.Model):
    id = db.Column(db.Integer, nullable = False, unique = True, primary_key = True)
    titre = db.Column(db.String(80), nullable = False)
    descript = db.Column(db.String(1000))
    commanditaire = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable = False)
    chefDeProjet = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    dateDebut = db.Column(db.Date, default = date.today, nullable=False)
    dateFin = db.Column(db.Date)
    autorisations = db.relationship('Autorisations', backref='projet', lazy=True, cascade="all, delete-orphan")
    jalons = db.relationship('Jalons', backref='projet', lazy=True, order_by="Jalons.idInterne", cascade="all, delete-orphan")
    domaines = db.relationship('Domaines', backref='projet', lazy=True, cascade="all, delete-orphan")
    documents = db.relationship('Documents', backref='projet', lazy=True, cascade="all, delete-orphan")
    client = db.relationship('Clients', back_populates='projets')
 #modif 

 