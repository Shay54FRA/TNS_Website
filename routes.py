from flask import Flask, render_template, redirect, url_for, request, session, flash
import sqlite3
from models import Projets, Intervenants, Autorisations, Jalons, Members, Clients, Domaines, Specialisations, User
from forms import NouveauProjetForm, JalonForm
from database import db
from datetime import date, datetime
from flask_login import login_user, logout_user, login_required, current_user
from app import app, db, login_manager


# Base De Données
BDD = "instance/database.db"

@app.context_processor
def inject_user():
    """
    Fonction qui va permettre d'injecter ces variables dans toutes les templates directement
    """

    if current_user.is_authenticated:

        return {
            'prenom': current_user.prenom,
            'nom': current_user.nom,
            'statut': current_user.role
        }
    
    return {}

@login_manager.user_loader
def load_user(user_id):
    """Charge un utilisateur par son ID (member ou intervenant)"""
    conn = sqlite3.connect(BDD)
    cur = conn.cursor()
    
    cur.execute('SELECT id, username, nom, prenom FROM members WHERE id=?', (user_id,))
    result = cur.fetchone()
    if result:
        conn.close()
        return User(result[0], result[1], result[2], result[3], "member")
    
    cur.execute('SELECT id, username, nom, prenom FROM intervenants WHERE id=?', (user_id,))
    result = cur.fetchone()
    conn.close()
    if result:
        return User(result[0], result[1], result[2], result[3], "intervenant")
    
    return None

# ROUTE POUR CONNEXION
@app.route('/', methods=['GET','POST'])
def connexion():
    error = ''
    if request.method == 'POST':
        username = request.form['user']
        motdepasse = request.form['password']
        conn = sqlite3.connect(BDD)
        cur = conn.cursor()
        
        # Vérification members
        cur.execute('SELECT id, username, nom, prenom FROM members WHERE username=? AND mdp=?', (username, motdepasse))
        result = cur.fetchone()
        if result:
            user = User(result[0], result[1], result[2], result[3], "member")
            login_user(user)
            conn.close()
            return redirect(url_for('accueil'))
        
        # Vérification intervenants
        cur.execute('SELECT id, username, nom, prenom FROM intervenants WHERE username=? AND mdp=?', (username, motdepasse))
        result = cur.fetchone()
        conn.close()
        if result:
            user = User(result[0], result[1], result[2], result[3], "intervenant")
            login_user(user)
            return redirect(url_for('accueil'))

        error = 'Identifiant ou mot de passe incorrect.'
    return render_template('Connexion.html', error=error)

@app.route('/deconnexion')
@login_required
def deconnexion():
    logout_user()
    return redirect(url_for('connexion'))


@app.route('/accueil')
@login_required
def accueil():
    user_id = current_user.id

    # 1. Projet le plus récent de l'utilisateur
    projet_recent = Projets.query.filter_by(chefDeProjet=user_id).order_by(Projets.id.desc()).first()

    # 2. Client associé au projet récent
    client_recent = Clients.query.get(projet_recent.commanditaire) if projet_recent else None

    # 3. Gestion du jalon actuel pour la carte d'accueil
    jalon_actuel = None
    date_limite_jalon = None
    jalon_actuel_obj = None

    if projet_recent:
        # On récupère le prochain jalon à venir (le plus proche dans le futur ou le premier trouvé)
        jalon_actuel_obj = Jalons.query.filter_by(idProjet=projet_recent.id).order_by(Jalons.echeance.asc()).first()

        if jalon_actuel_obj:
            jalon_actuel = jalon_actuel_obj.titre
            date_limite_jalon = jalon_actuel_obj.echeance

    # 4. Calcul du badge d'urgence
    badge_jalon = None
    couleur_badge_jalon = 'badge purple'

    if date_limite_jalon:
        echeance_date = date_limite_jalon
        if isinstance(date_limite_jalon, datetime):
            echeance_date = date_limite_jalon.date()

        today = datetime.now().date()
        jours_restants = (echeance_date - today).days

        if jours_restants <= 3:
            badge_jalon = "Urgent"
            couleur_badge_jalon = 'badge orange'
        else:
            badge_jalon = "Non Urgent"
            couleur_badge_jalon = 'badge green'

    # 5. Récupération de TOUS les projets avec calcul de la date de fin
    projets_utilisateur = Projets.query.filter_by(chefDeProjet=user_id).order_by(Projets.id.desc()).all()

    for p in projets_utilisateur:
        # On cherche le jalon qui a l'échéance la plus lointaine pour ce projet
        dernier_jalon = Jalons.query.filter_by(idProjet=p.id).order_by(Jalons.echeance.desc()).first()
        if dernier_jalon:
            # On formate la date proprement (ex: 08 Jan 2026)
            p.date_fin_formatee = dernier_jalon.echeance.strftime('%d %b %Y')
        else:
            p.date_fin_formatee = "Non définie"

    return render_template(
        'Accueil.html',
        projet=projet_recent,
        client=client_recent,
        user=current_user,
        jalon_actuel=jalon_actuel,
        date_limite_jalon=date_limite_jalon,
        badge_jalon=badge_jalon,
        couleur_badge=couleur_badge_jalon,
        jalon=jalon_actuel_obj,
        projets_utilisateur=projets_utilisateur
    )


@app.route("/projets/<int:projet_id>")
@login_required
def afficherProjet_depuis_Accueil(projet_id):
    projet = Projets.query.filter_by(id=projet_id).first()
    return render_template("ProfileProjet.html", projet=projet, date=date.today())


@app.route('/projets')
@login_required
def projets():
    liste_projets = Projets.query.all()
    return render_template('Projets.html', projets = liste_projets)

@app.route("/projets/<int:projet_id>")
@login_required
def afficherProjet(projet_id):
    projet = Projets.query.filter_by(id = projet_id).first()
    return render_template("ProfileProjet.html", projet=projet, date=date.today())

@app.route('/projet/<int:projet_id>/jalon', methods=['GET', 'POST'])
@app.route('/projet/<int:projet_id>/jalon/<int:jalon_id>', methods=['GET', 'POST'])
@login_required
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
@login_required
def supprimer_jalon(jalon_id):
    jalon = Jalons.query.get_or_404(jalon_id)
    p_id = jalon.idProjet
    db.session.delete(jalon)
    db.session.commit()
    return redirect(url_for('afficherProjet', projet_id=p_id))

@app.route("/projets/creer_projet", methods=["GET", "POST"])
@login_required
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
@login_required
def supprimer_projet(projet_id):

    projet = Projets.query.get_or_404(projet_id)

    try:
        # Supprimer d'abord les dépendances
        db.session.delete(projet)
        db.session.commit()
        flash('Le projet a été supprimé avec succès.', 'success')

    except Exception as e:

        db.session.rollback()
        flash('Erreur lors de la suppression.', 'danger')
        
    return redirect(url_for('projets'))

@app.route('/projet/modifier/<int:projet_id>', methods=['GET', 'POST'])
@login_required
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

    # Au premier chargement, on coche manuellement les intervenants et domaines actuels
    if request.method == 'GET':
        form.intervenants.data = [str(a.idIntervenant) for a in Autorisations.query.filter_by(idProjet=projet.id).all()]
        form.domaines.data = [str(d.domaine) for d in Domaines.query.filter_by(idProjet=projet.id).all()]
        form.commanditaire.data = str(projet.commanditaire)
        form.description.data = projet.descript
        form.chefDeProjet.data = projet.chefDeProjet
        form.echeance.data = projet.jalons[-1].echeance

    return render_template('CreerProjet.html', form=form, edit_mode=True)

@app.route('/clients')
@login_required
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

# Route vers liste-clients
@app.route('/liste-clients')
@login_required
def liste_clients_complete():

    conn = sqlite3.connect(BDD)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # On récupère tous les clients
    cursor.execute("SELECT * FROM clients ORDER BY id DESC")
    tous_les_clients = cursor.fetchall()
    
    conn.close()
    return render_template('ListeClients.html', clients=tous_les_clients)

@app.route('/delete-clients', methods=['POST'])
@login_required
def delete_clients():

    client_ids = request.form.getlist('client_ids')

    if client_ids:

        conn = sqlite3.connect(BDD)
        cursor = conn.cursor()

        placeholders = ','.join(['?'] * len(client_ids))

        cursor.execute(f"DELETE FROM clients WHERE id IN ({placeholders})", client_ids)

        conn.commit()
        conn.close()

    return redirect(url_for('liste_clients_complete'))

@app.route('/add-client', methods=['POST'])
@login_required
def add_client():

    # Récupération des données du formulaire
    entreprise = request.form.get('entreprise')
    prenom = request.form.get('prenom')
    nom = request.form.get('nom')
    email = request.form.get('email')

    # Insertion dans bdd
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

    # Redirection vers la liste complète pour voir le nouveau client
    return redirect(url_for('liste_clients_complete'))

@app.route('/intervenants')
@login_required
def intervenants():
    return render_template('Intervenants.html')

@app.route('/parametres')
@login_required
def parametres():
    return render_template('Parametres.html')

@app.route('/user', methods=['GET', 'POST'])
@login_required
def user():
    member = Members.query.filter_by(id=current_user.id).first()
    inter = Intervenants.query.filter_by(id=current_user.id).first()

    L_domaines = [
        ('dev_web', 'Développement Web'),
        ('cyber', 'Cybersécurité'),
        ('ia', 'Intelligence Artificielle'),
        ('data', 'Data Science'),
        ('infra', 'Infrastructure & Cloud'),
        ('mobile', 'Développement Mobile'),
    ]

    if request.method == 'POST':
        # Mise à jour des compétences
        if 'submit_skills' in request.form and inter:
            for domaine_id, domaine_name in L_domaines:
                lvl = request.form.get(f'skill_{domaine_id}')
                if lvl is not None:
                    lvl = int(lvl)
                    spec = Specialisations.query.filter_by(id=inter.id, domaine=domaine_id).first()
                    if spec:
                        spec.niveau = lvl
                    else:
                        db.session.add(Specialisations(id=inter.id, domaine=domaine_id, niveau=lvl))
            db.session.commit()
            flash("Compétences enregistrées !")
            return redirect(url_for('user'))

    # Préparer les niveaux pour le template
    user_skills = {}
    if inter:
        specs = Specialisations.query.filter_by(id=inter.id).all()
        user_skills = {s.domaine: s.niveau for s in specs}

    return render_template('User.html',
                           prenom=member.prenom,
                           nom=member.nom,
                           email=member.email,
                           statut=member.statut,
                           liste_domaines=L_domaines,
                           user_skills=user_skills)
