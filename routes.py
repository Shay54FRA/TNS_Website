from flask import Flask, render_template, redirect, url_for
import sqlite3
from models import Projets


# Création de l'application
app = Flask(__name__)

@app.route('/accueil')
def accueil():
    return render_template('Accueil.html')

@app.route('/projets')
def projets():
    liste_projets = Projets.query.all()
    return render_template('Projets.html', projets = liste_projets)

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