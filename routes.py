from flask import Flask, render_template, redirect, url_for, request
import sqlite3
from models import Projets, Intervenants, Autorisations, Jalons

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
    liste_id_intervenant = Autorisations.query.filter_by(idIntervenant = projet_id).all()
    intervenants = Intervenants.query.filter(Intervenants.id.in_(liste_id_intervenant)).all()
    jalons = Jalons.query.filter_by(idProjet = projet_id)
    return render_template("ProfileProjet.html", projet=projet, intervenants = intervenants, jalons = jalons)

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





@app.route('/intervenants',  methods=['GET', 'POST'])
def intervenants():
    conn = sqlite3.connect(BDD)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Ici on récupère TOUS les intervenants 
    cursor.execute("SELECT * FROM intervenants ORDER BY id DESC")
    tous_les_intervenants = cursor.fetchall()

    conn.close()
    return render_template('Intervenants.html', intervenants=tous_les_intervenants)
    
@app.route('/SupprimerIntervenant',  methods=['GET', 'POST'])
def SupprimerIntervenant():
    if request.method == 'POST':
        intervenant_id = request.form.get('intervenant_id')
        if intervenant_id:
            conn = sqlite3.connect(BDD)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM intervenants WHERE id = ?", (intervenant_id,))
            conn.commit()
            conn.close()
    return redirect(url_for('intervenants'))

@app.route('/ModifierIntervenant/<int:intervenant_id>', methods=['GET', 'POST'])
def ModifierIntervenant(intervenant_id):
    if request.method == 'GET':
        conn = sqlite3.connect(BDD)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM intervenants WHERE id = ?", (intervenant_id,))
        intervenant = cursor.fetchone()
        conn.close()
        return render_template('ModifierIntervenant.html', intervenant=intervenant)
    if request.method == 'POST':
        intervenant_id = request.form.get('intervenant_id')
        nom = request.form.get('nom')
        prenom = request.form.get('prenom')
        email = request.form.get('email')
        disponible = True if request.form.get('disponible') else False

        if intervenant_id:
            conn = sqlite3.connect(BDD)
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE intervenants
                SET nom = ?, prenom = ?, email = ?, disponible = ?
                WHERE id = ?
            ''', (nom, prenom, email, disponible, intervenant_id))
            conn.commit()
            conn.close()
        return redirect('/intervenants')
    return render_template('ModifierIntervenant.html', intervenant=intervenant)

@app.route('/AjouterIntervenants', methods=['GET', 'POST'])
def AjouterIntervenants():
    if request.method == 'POST':
        username = request.form.get('username')
        mdp = request.form.get('mdp')
        nom = request.form.get('nom')
        prenom = request.form.get('prenom')
        email = request.form.get('email')
        disponible = True if request.form.get('disponible') else False

        
        if username and mdp:
            conn = sqlite3.connect(BDD)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO intervenants (username, mdp, nom, prenom, email, disponible)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (username, mdp, nom, prenom, email, disponible))
            conn.commit()
            conn.close()
        return redirect('/intervenants')
    return render_template('AjouterIntervenants.html')


@app.route('/parametres')
def parametres():
    return render_template('Parametres.html')

@app.route('/deconnexion')
def deconnexion():
    return redirect(url_for('connexion'))