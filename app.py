from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# BASE DE DONNEES
BDD = 'base_de_donnees.db'

@app.route('/', methods=['GET','POST'])
def connexion():

    # INITIALISATION :
    error = ''
    
    if request.method == 'POST':  # si on a cliqué sur le bouton pour se connecter

        # RECUPERATION IDENTIFIANT + MDP
        identifiant = request.form['user'] # recuperation depuis input dans balise <form>
        motdepasse = request.form['password']
        
        # CONNEXION A LA BDD
        connexion_db = sqlite3.connect(BDD)

        curseur = connexion_db.cursor() # cureseur qui va permettre de parcourir la bdd
        
        # cherche si l'identifiant et le mot de passe sont corrects
        curseur.execute('SELECT * FROM users WHERE id=? AND mdp=?', (identifiant, motdepasse))
        resultat = curseur.fetchone()  # prend la première ligne trouvée, si trouvée -> resultat = True sinon False

        # mais si on voulait avoir toutes les lignes où on a id et mdp -> utiliser méthode fetchall()
        
        # FERMETURE DE LA BDD
        connexion_db.close()
        
        if resultat:
            return render_template('Accueil.html')  # si tout est bon on va sur la page d'accueil
        
        else:
            error = 'Identifiant ou mot de passe incorrect.'
    
    return render_template('Connexion.html', error=error)

# Nouvelle route pour se déconnecter
@app.route('/deconnexion')
def deconnexion():
    # On redirige l'utilisateur vers la fonction 'connexion' (qui est la route '/')
    # Cela va relancer la fonction connexion(), qui va voir qu'on n'est pas en POST,
    # et donc afficher la page Connexion.html.
    return redirect(url_for('connexion'))

@app.route('/projets')
def projets():
    # Redirection vers la page des projets
    return render_template('Projets.html')

@app.route('/accueil')
def accueil():
    # Redirection vers la page d'accueil
    return render_template('Accueil.html')

@app.route('/clients')
def clients():
    # Redirection vers la page des clients
    return render_template('Clients.html')

@app.route('/parametres')
def parametres():
    # Redirection vers la page des paramètres
    return render_template('Parametres.html')

if __name__ == '__main__':
    app.run(debug=True)
