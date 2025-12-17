from flask import render_template, request
from routes import app # importation de l'application
import sqlite3


# BASE DE DONNEES (reste ici car utilisé par la fonction connexion)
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


if __name__ == '__main__':
    app.run(debug=True)
