from flask import Flask
from database import db
from flask_login import LoginManager

# Création de l'application
app = Flask(__name__)
app.secret_key = 'une_cle_secrete_tres_longue_et_complexe'

# Configuration de SQLAlchemy
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///database.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialisation BDD
db.init_app(app)

# Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'connexion'

# Importer les routes
from routes import *

if __name__ == '__main__':
    app.run(debug=True)
