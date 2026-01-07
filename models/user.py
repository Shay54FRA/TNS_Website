from flask_login import UserMixin

class User(UserMixin):
    def __init__(self, id, username, nom, prenom, role):
        self.id = id
        self.username = username
        self.nom = nom
        self.prenom = prenom
        self.role = role  # "member" ou "intervenant"
