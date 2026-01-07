from database import db
from datetime import datetime

class Clients(db.Model):
    __tablename__ = 'clients'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    tel = db.Column(db.String(20))
    entreprise = db.Column(db.String(100))
    projets = db.relationship('Projets', back_populates='client', cascade="all, delete-orphan")
    documents = db.relationship('Documents', backref='client', cascade="all, delete-orphan")
    communications = db.relationship('Communications', backref='client', order_by="desc(Communications.date_crea)")


class Communications(db.Model):
    __tablename__ = 'communications'
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    intervenant_id = db.Column(db.Integer, db.ForeignKey('intervenants.id'), nullable=False)
    type_com = db.Column(db.String(50), nullable=False)
    objet = db.Column(db.String(255), nullable=False)
    date_crea = db.Column(db.DateTime, default=datetime.now)

    
    @property
    def date_formattee(self):
        if self.date_crea is None:
            return ""
        return self.date_crea.strftime("%d/%m/%Y %H:%M")

class DocumentsClients(db.Model): #Modif ici
    __tablename__ = 'documentsclients' 
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    nom = db.Column(db.String(255), nullable=False)
    extension = db.Column(db.String(10), nullable=False)
    taille = db.Column(db.String(50))
    date_crea = db.Column(db.DateTime, default=datetime.now)