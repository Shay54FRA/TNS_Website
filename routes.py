from flask import Flask, render_template, redirect, url_for, request, flash
import sqlite3
from models import Projets, Intervenants, Autorisations, Jalons, Members, Clients, Domaines
from forms import NouveauProjetForm
from database import db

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
    chefDeProjet = Members.query.filter_by( id = projet.chefDeProjet)
    return render_template("ProfileProjet.html", projet=projet, intervenants = liste_intervenants, chefDeProjet = chefDeProjet)

@app.route("/projets/creer_projet", methods=["GET", "POST"])
def creer_projet():
    form = NouveauProjetForm()
    
    # On récupère tous les intervenants de la BDD pour remplir le formulaire
    intervenants = Intervenants.query.all()
    form.intervenants.choices = [(str(i.id), i.username) for i in intervenants]

    clients = Clients.query.all()
    form.commanditaire.choices = [(str(i.id), i.entreprise) for i in clients]

    members = Members.query.all()
    form.chefDeProjet.choices = [(str(i.id), i.username) for i in members]

    if form.validate_on_submit():
        nouveau_projet = Projets(
            titre=form.titre.data,
            descript=form.description.data,
            commanditaire=int(form.commanditaire.data),
            chefDeProjet=int(form.chefDeProjet.data)
        )
        db.session.add(nouveau_projet)

        nouveau_jalon = Jalons(
            id=1,
            titre="Projet terminé",
            descript="Jalon final qui signe la complétion du projet",
            echeance=form.echeance.data,
            idCreateur=int(form.chefDeProjet.data),
            projet=nouveau_projet
        )
        db.session.add(nouveau_jalon)

        for domaine in form.domaines.data:
            nouveau_domaine = Domaines(
                projet=nouveau_projet,
                domaine=domaine
            )
            db.session.add(nouveau_domaine)

        for intervenant in form.intervenants.data:
            nouvelle_autorisation = Autorisations(
                idIntervenant=int(intervenant),
                projet=nouveau_projet
            )
            db.session.add(nouvelle_autorisation)

        db.session.commit()

        flash('Le projet a été créé avec succès !', 'success')
        return redirect(url_for('projets'))

    return render_template('CreerProjet.html', form=form)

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
    
    # On considère ici que "Client Actif" est le statut par défaut
    cursor.execute("SELECT COUNT(*) as actifs FROM clients") 
    val_actifs = cursor.fetchone()['actifs'] # À adapter selon la colonne statut
    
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