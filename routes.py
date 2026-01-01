from flask import Flask, render_template, redirect, url_for
import sqlite3
from models import Projets, Intervenants, Autorisations, Jalons, Members


# Création de l'application
app = Flask(__name__)

@app.route('/accueil')
def accueil():
    return render_template('Accueil.html')

@app.route('/projets')
def projets():
    liste_projets = Projets.query.all()
    return render_template('Projets.html', projets = liste_projets)

@app.route("/projets/<int:projet_id>")
def afficherProjet(projet_id):
    projet = Projets.query.filter_by(id = projet_id).first()
    liste_auto = Autorisations.query.filter_by(idProjet = projet_id).all()
    liste_intervenants = []
    for autorisation in liste_auto:
        liste_intervenants.append(autorisation.intervenant)
    jalons = Jalons.query.filter_by(idProjet = projet_id)
    chefDeProjet = Members.query.filter_by( id = projet.chefDeProjet)
    return render_template("ProfileProjet.html", projet=projet, intervenants = liste_intervenants, jalons = jalons, chefDeProjet = chefDeProjet)

@app.route('/clients')
def clients():
    return render_template('Clients.html')

@app.route('/intervenants')
def intervenants():
    return render_template('Intervenants.html')

@app.route('/parametres')
def parametres():
    return render_template('Parametres.html')

@app.route('/deconnexion')
def deconnexion():
    return redirect(url_for('connexion'))