from models import Projets, Clients, Members
from database import db
from datetime import date

def test_creation_client(app):
    """Test si on peut créer un client dans la BDD virtuelle"""
    with app.app_context():
        client = Clients(nom="Dupont", entreprise="Tesla", email="elon@tesla.com")
        db.session.add(client)
        db.session.commit()

        assert client.id is not None
        assert Clients.query.count() == 1

def test_relation_projet(app):
    """Test de la relation entre Projet, Chef de projet et Client"""
    with app.app_context():
        # 1. Créer les dépendances
        chef = Members(username="chef", mdp="x", nom="Chef", prenom="P", email="c@c.com")
        client = Clients(nom="Client", entreprise="SpaceX")
        db.session.add_all([chef, client])
        db.session.commit()

        # 2. Créer le projet
        projet = Projets(titre="Fusée", commanditaire=client.id, chefDeProjet=chef.id)
        db.session.add(projet)
        db.session.commit()

        # 3. Vérifier que SQLAlchemy fait bien le lien
        recup_projet = Projets.query.first()
        assert recup_projet.client.entreprise == "SpaceX"
        assert recup_projet.chefDeProj.username == "chef"