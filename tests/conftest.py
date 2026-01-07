import pytest

import sys
import os

# On récupère le chemin du dossier courant (tests/)
current_dir = os.path.dirname(os.path.abspath(__file__))
# On récupère le chemin du dossier parent (racine du projet)
parent_dir = os.path.dirname(current_dir)
# On ajoute la racine au sys.path pour que Python trouve 'app.py'
sys.path.insert(0, parent_dir)


from app import app as flask_app
from database import db
from models import Members, Intervenants

@pytest.fixture
def app():
    # Configuration spécifique pour le TEST
    flask_app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", # BDD en RAM (volatile)
        "WTF_CSRF_ENABLED": False, # Désactive la sécurité CSRF pour simplifier les POST
        "cn_secret_key": "test_key"
    })

    # On crée les tables vides pour chaque test
    with flask_app.app_context():
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()

# Fixture pour créer un utilisateur connecté (nécessaire pour 90% de tes routes)
@pytest.fixture
def auth_client(client, app):
    with app.app_context():
        # On crée un membre "admin" pour les tests
        user = Members(username="test_user", mdp="1234", nom="Test", prenom="User", email="test@test.com", statut="admin")
        db.session.add(user)
        db.session.commit()

    # On simule la connexion via la route '/'
    client.post('/', data={'user': 'test_user', 'password': '1234'}, follow_redirects=True)
    return client