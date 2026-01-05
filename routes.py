from flask import Flask, render_template, redirect, url_for, request, session, flash
import sqlite3
from models import Projets, Intervenants, Autorisations, Jalons, Members, Clients, Domaines, Specialisations
from forms import NouveauProjetForm, JalonForm
from database import db
from datetime import date

BDD = "instance/database.db"
# Création de l'application
app = Flask(__name__)
app.secret_key = 'une_cle_secrete_tres_longue_et_complexe'


@app.context_processor
def inject_user():
    """
    Fonction qui va permettre d'injecter ces variables dans toutes les templates directement
    """

    if 'username' in session:

        return {
            'prenom': session.get('prenom', ''),
            'nom': session.get('nom', ''),
            'statut': session.get('statut', 'Membre')
        }
    
    return {}

@app.route('/accueil')
def accueil():
    """
    prenom_session=session.get('prenom','Utilisateur')
    nom_session = session.get('nom','Utilisateur')
    statut_session = session.get('statut','Utilisateur')
    """
    return render_template('Accueil.html')

@app.route('/projets')
def projets():
    liste_projets = Projets.query.all()
    return render_template('Projets.html', projets = liste_projets)

@app.route("/projets/<int:projet_id>")
def afficherProjet(projet_id):
    projet = Projets.query.filter_by(id = projet_id).first()
    return render_template("ProfileProjet.html", projet=projet, date=date.today())

@app.route('/projet/<int:projet_id>/jalon', methods=['GET', 'POST'])
@app.route('/projet/<int:projet_id>/jalon/<int:jalon_id>', methods=['GET', 'POST'])
def gestion_jalon(projet_id, jalon_id=None):
    projet = Projets.query.get_or_404(projet_id)
    jalon = Jalons.query.get((jalon_id, projet_id)) if jalon_id else None
    
    form = JalonForm(obj=jalon)
    
    if form.validate_on_submit():
        if not jalon:
            # AJOUT : Le nouvel ID sera automatiquement le plus grand (dernier dans l'ordre)
            jalon = Jalons(idProjet=projet.id)
        
        form.populate_obj(jalon)
        jalon.echeance = form.echeance.data
        
        db.session.add(jalon)
        db.session.commit()
        return redirect(url_for('afficherProjet', projet_id=projet.id))

    return render_template('ModifierJalon.html', form=form, projet=projet, edit_mode=bool(jalon))

@app.route('/jalon/supprimer/<int:jalon_id>', methods=['POST'])
def supprimer_jalon(jalon_id):
    jalon = Jalons.query.get_or_404(jalon_id)
    p_id = jalon.idProjet
    db.session.delete(jalon)
    db.session.commit()
    return redirect(url_for('afficherProjet', projet_id=p_id))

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

@app.route('/projet/supprimer/<int:projet_id>', methods=['POST'])
#@login_required # Quand on utilisera Flask-Login
def supprimer_projet(projet_id):
    projet = Projets.query.get_or_404(projet_id)
    try:
        # Supprimer d'abord les dépendances si nécessaire (ou laisser CASCADE faire)
        db.session.delete(projet)
        db.session.commit()
        flash('Le projet a été supprimé avec succès.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Erreur lors de la suppression.', 'danger')
        
    return redirect(url_for('projets'))

@app.route('/projet/modifier/<int:projet_id>', methods=['GET', 'POST'])
#@login_required
def modifier_projet(projet_id):
    projet = Projets.query.get_or_404(projet_id)

    form = NouveauProjetForm(obj=projet)
    
    form.commanditaire.choices = [(str(c.id), c.entreprise) for c in Clients.query.all()]
    form.intervenants.choices = [(str(i.id), i.username) for i in Intervenants.query.all()]
    form.chefDeProjet.choices = [(str(m.id), m.username) for m in Members.query.all()]

    if form.validate_on_submit():


        projet.titre = form.titre.data
        projet.descript = form.description.data
        projet.dateFin = form.echeance.data
        projet.commanditaire = int(form.commanditaire.data)

        # Supprime les anciennes autorisations pour ce projet
        Autorisations.query.filter_by(idProjet=projet.id).delete()
        Domaines.query.filter_by(idProjet=projet.id).delete()
        for inter_id in form.intervenants.data:
            nouvelle_auto = Autorisations(idProjet=projet.id, idIntervenant=int(inter_id))
            db.session.add(nouvelle_auto)
        for domaine in form.domaines.data:
            nouveau_domaine = Domaines(idProjet=projet.id, domaine=domaine)
            db.session.add(nouveau_domaine)

        db.session.commit()
        flash('Projet mis à jour !', 'success')
        return redirect(url_for('afficherProjet', projet_id=projet.id))

    # 6. Au premier chargement, on coche manuellement les intervenants et domaines actuels
    if request.method == 'GET':
        form.intervenants.data = [str(a.idIntervenant) for a in Autorisations.query.filter_by(idProjet=projet.id).all()]
        form.domaines.data = [str(d.domaine) for d in Domaines.query.filter_by(idProjet=projet.id).all()]
        form.commanditaire.data = str(projet.commanditaire)
        form.description.data = projet.descript
        form.chefDeProjet.data = projet.chefDeProjet
        form.echeance.data = projet.jalons[-1].echeance

    return render_template('CreerProjet.html', form=form, edit_mode=True)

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

@app.route('/add-client', methods=['POST'])
def add_client():
    # 1. Récupération des données du formulaire (depuis ta modale)
    entreprise = request.form.get('entreprise')
    prenom = request.form.get('prenom')
    nom = request.form.get('nom')
    email = request.form.get('email')

    # 2. Insertion dans database.db
    if entreprise and email: # Petite vérification de sécurité
        conn = sqlite3.connect(BDD)
        cursor = conn.cursor()
        
        try:
            # On insère les 4 valeurs dans la table clients
            cursor.execute(
                "INSERT INTO clients (entreprise, prenom, nom, email) VALUES (?, ?, ?, ?)",
                (entreprise, prenom, nom, email)
            )
            conn.commit()
        except Exception as e:
            print(f"Erreur lors de l'ajout du client : {e}")
            conn.rollback()
        finally:
            conn.close()

    # 3. Redirection vers la liste complète pour voir le nouveau client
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

@app.route('/user', methods=['GET', 'POST'])
def user():
    if 'username' not in session:
        return redirect(url_for('connexion'))

    username = session['username']
    member = Members.query.filter_by(username=username).first()
    # On cherche l'intervenant pour les compétences
    inter = Intervenants.query.filter_by(username=username).first()

    if request.method == 'POST':
        # 1. Mise à jour des infos personnelles
        if 'submit_info' in request.form:
            member.prenom = request.form.get('prenom')
            member.nom = request.form.get('nom')
            member.email = request.form.get('email')
            db.session.commit()
            session['prenom'] = member.prenom # Mise à jour de la session
            flash("Informations personnelles enregistrées !")

        # 2. Mise à jour des compétences
        if 'submit_skills' in request.form and inter:
            competences = ['IA', 'HTML', 'CSS', 'JAVA', 'Python', 'SQL', 'JS', 'Git']
            for skill in competences:
                lvl = request.form.get(f'skill_{skill}')
                if lvl:
                    spec = Specialisations.query.filter_by(idIntervenant=inter.id, domaine=skill).first()
                    if spec:
                        spec.niveau = int(lvl)
                    else:
                        db.session.add(Specialisations(idIntervenant=inter.id, domaine=skill, niveau=int(lvl)))
            db.session.commit()
            flash("Compétences enregistrées !")

        return redirect(url_for('user'))

    # Préparation des compétences pour le template
    user_skills = {}
    if inter:
        specs = Specialisations.query.filter_by(idIntervenant=inter.id).all()
        user_skills = {s.domaine: s.niveau for s in specs}

    return render_template('User.html', 
                           prenom=member.prenom, nom=member.nom, 
                           email=member.email, statut=member.statut, 
                           user_skills=user_skills)