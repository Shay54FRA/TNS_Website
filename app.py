from flask import render_template, request, session, redirect, url_for
# from extensions import db
from database import db
from routes import app # importation de l'application
import sqlite3
from models import Members, Intervenants, Projets, Clients, Jalons, Specialisations, Autorisations

app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///database.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False



# BDD.init_app(app)

def init_db():
    # Connexion au fichier de base de données
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Lecture du fichier .sql
    with open('db.sql', 'r') as f:
        sql_script = f.read()
    
    # Exécution de toutes les commandes SQL du fichier
    cursor.executescript(sql_script)
    
    conn.commit()
    conn.close()

init_db()

db.init_app(app)

def projet_doublon(projet):
    doublon = Projets.query.filter_by(
        id = projet.id
    ).first()
    if doublon:
        return True
    return False

with app.app_context():
    db.create_all()

    projets_to_add = [Projets(id = 1, titre = "Test", descript = "c'est vraiment un test", commanditaire = "moi-même", chefDeProjet = "moi aussi")]
    for projet in projets_to_add:
        if not projet_doublon(projet):
            db.session.add(projet)
            db.session.commit()

# BASE DE DONNEES (reste ici car utilisé par la fonction connexion)
BDD = "database.db"

@app.route('/', methods=['GET','POST'])
def connexion():

    # INITIALISATION :
    error = ''
    
    if request.method == 'POST':  # si on a cliqué sur le bouton pour se connecter

        # RECUPERATION IDENTIFIANT + MDP
        username = request.form['user'] # recuperation depuis input dans balise <form>
        motdepasse = request.form['password']
        
        # CONNEXION A LA BDD
        connexion_db = sqlite3.connect(BDD)

        curseur = connexion_db.cursor() # curseur qui va permettre de parcourir la bdd
        
        # cherche si l'identifiant et le mot de passe sont corrects
        curseur.execute('SELECT * FROM members WHERE username=? AND mdp=?', (username, motdepasse))
        resultat = curseur.fetchone()  # prend la première ligne trouvée, si trouvée -> resultat = True sinon False

        # mais si on voulait avoir toutes les lignes où on a id et mdp -> utiliser méthode fetchall()

        # FERMETURE DE LA BDD
        connexion_db.close()
        
        if resultat:
            # ON ENREGISTRE LES INFOS DANS LA SESSION
            session['username'] = resultat[1] 

        # On récupère le prénom qui est en 5ème position (index 4)
            # On vérifie si resultat[4] n'est pas None
            if resultat[4]:
                session['prenom'] = resultat[4]
            else:
                session['prenom'] = resultat[1] # Par défaut, on prend l'username

            return render_template('Accueil.html',prenom=session['prenom'])  # si tout est bon on va sur la page d'accueil
        
        else:
            error = 'Identifiant ou mot de passe incorrect.'
    
    return render_template('Connexion.html', error=error)


if __name__ == '__main__':
    app.run(debug=True)
