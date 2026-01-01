from flask import Flask, render_template, redirect, url_for, request
import sqlite3
from models import Projets, Intervenants, Autorisations, Jalons, Members

BDD = "database.db"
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
    conn = sqlite3.connect(BDD)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Récupération des 2 derniers clients
    cursor.execute("SELECT * FROM clients ORDER BY id DESC LIMIT 2")
    liste_clients = cursor.fetchall()
    
    # Calcul des statistiques pour les compteurs
    cursor.execute("SELECT COUNT(*) as total FROM clients")
    res_total = cursor.fetchone()
    val_total = res_total['total'] if res_total else 0
    
    # On considère ici que "Client Actif" est ton statut par défaut
    cursor.execute("SELECT COUNT(*) as actifs FROM clients") 
    val_actifs = cursor.fetchone()['actifs'] # À adapter selon ta colonne statut
    
    conn.close()
    return render_template('Clients.html', clients=liste_clients, total=val_total, actifs=val_actifs)

#Route vers liste-clients

@app.route('/liste-clients')
def liste_clients_complete():
    conn = sqlite3.connect(BDD)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Ici on récupère TOUS les clients 
    cursor.execute("SELECT * FROM clients ORDER BY id DESC")
    tous_les_clients = cursor.fetchall()
    
    conn.close()
    return render_template('ListeClients.html', clients=tous_les_clients)

@app.route('/delete-clients', methods=['POST'])
def delete_clients():
    client_ids = request.form.getlist('client_ids')
    if client_ids:
        conn = sqlite3.connect(BDD)
        cursor = conn.cursor()
        # On utilise "id" comme défini dans votre db.sql
        placeholders = ','.join(['?'] * len(client_ids))
        cursor.execute(f"DELETE FROM clients WHERE id IN ({placeholders})", client_ids)
        conn.commit()
        conn.close()
    return redirect(url_for('liste_clients_complete'))

@app.route('/intervenants')
def intervenants():
    return render_template('Intervenants.html')

@app.route('/parametres')
def parametres():
    return render_template('Parametres.html')

@app.route('/deconnexion')
def deconnexion():
    return redirect(url_for('connexion'))