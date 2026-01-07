from flask import Flask, render_template, redirect, url_for, request, session, flash, jsonify, send_from_directory
import sqlite3
from models import Projets, Intervenants, Autorisations, Jalons, Members, Clients, Domaines, Specialisations, User, DomainesMembers, Documents
from forms import NouveauProjetForm, JalonForm, UploadDocForm
from database import db
from datetime import date, datetime
import os
from flask_login import login_user, logout_user, login_required, current_user
from app import app, db, login_manager
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
from models.specialisations import Specialisations 



# Base De Données
BDD = "instance/database.db"

# FONCTIONS :
def role_user():
    """
    Fonction pour avoir le rôle d'un user (trésorier,... si user = member, et intervenant si user=intervenant)
    """
    if current_user.role == 'member':
        member = Members.query.filter_by(id=current_user.id).first()
        statut = member.statut # président, trésorier,...
    else :
        inter = Intervenants.query.filter_by(id=current_user.id).first()
        statut = 'intervenant'
    return statut



# ROUTES
@app.context_processor
def inject_user():
    """
    Fonction qui va permettre d'injecter ces variables dans toutes les templates directement
    """

    if current_user.is_authenticated:

        statut = role_user()

        return {
            'prenom': current_user.prenom,
            'nom': current_user.nom,
            'statut': statut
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
        member_db = Members.query.filter_by(username=username).first()

        if member_db and check_password_hash(member_db.mdp, motdepasse):

            user = User(member_db.id, member_db.username, member_db.nom, member_db.prenom, "member")
            login_user(user)

            return redirect(url_for('accueil'))

        # Vérification dans la table Intervenants
        inter_db = Intervenants.query.filter_by(username=username).first()

        if inter_db and check_password_hash(inter_db.mdp, motdepasse):

            user = User(inter_db.id, inter_db.username, inter_db.nom, inter_db.prenom, "intervenant")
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
    today = datetime.now().date()

    #RÉCUPÉRATION DE TOUS LES PROJETS
    projets_intervenant_ids = [a.idProjet for a in Autorisations.query.filter_by(idIntervenant=user_id).all()]

    projets_bruts = Projets.query.filter((Projets.chefDeProjet == user_id) | (Projets.id.in_(projets_intervenant_ids))).all()

    projets_utilisateur = []
    
    for p in projets_bruts:

        # Trouver le jalon le plus lointain pour la date de fin du projet
        dernier_jalon = Jalons.query.filter_by(idProjet=p.id).order_by(Jalons.echeance.desc()).first()
        
        # Stockage de la date réelle pour le tri
        p.date_fin_reelle = dernier_jalon.echeance if dernier_jalon else datetime.max.date()

        # Formatage pour le tableau
        p.date_fin_formatee = dernier_jalon.echeance.strftime('%d %b %Y') if dernier_jalon else "Non définie"
        
        projets_utilisateur.append(p)

    # Tri de la liste complète par deadline la plus proche
    projets_utilisateur.sort(key=lambda projet: projet.date_fin_reelle) # Pour chaque projet dans la liste, on regarde sa propriété date_fin_reelle et on l'utilise pour le classement

    # DÉFINITION DU PROJET LE PLUS URGENT
    # On prend le premier de la liste triée
    projet_urgent = projets_utilisateur[0] if projets_utilisateur else None

    # CLIENT ET JALON ASSOCIÉS AU PROJET URGENT
    client_recent = None
    jalon_actuel_obj = None
    jalon_actuel_titre = "Aucun jalon"
    date_limite_jalon = None

    # INITIALISATION VARIABLES POUR BADGES
    badge_jalon = "Aucun"
    couleur_badge_jalon = 'badge purple'
    badge_projet = "Aucun"
    couleur_badge_projet = "badge purple"


    if projet_urgent:

        # CALCUL DU BADGE DU PROJET 
        date_fin_p = projet_urgent.date_fin_reelle

        if isinstance(date_fin_p, datetime):
            date_fin_p = date_fin_p.date()

        diff_projet = (date_fin_p - today).days

        if diff_projet < 0: # date dépassée
            badge_projet = "En retard"
            couleur_badge_projet = "badge red"

        elif diff_projet <= 3: # moins de 3 jours restant
            badge_projet = "Urgent"
            couleur_badge_projet = "badge orange"

        else:
            badge_projet = "En cours"
            couleur_badge_projet = "badge green"

        # CLIENT 
        client_recent = Clients.query.get(projet_urgent.commanditaire)

        # JALON
        jalon_actuel_obj = Jalons.query.filter_by(idProjet=projet_urgent.id).order_by(Jalons.echeance.asc()).first()

        if jalon_actuel_obj:

            jalon_actuel_titre = jalon_actuel_obj.titre
            date_limite_jalon = jalon_actuel_obj.echeance
            
            # CALCUL DU BADGE DU JALON
            echeance_j = date_limite_jalon
            if isinstance(echeance_j, datetime):
                echeance_j = echeance_j.date()

            diff_jalon = (echeance_j - today).days

            if diff_jalon < 0:
                badge_jalon = "En retard"
                couleur_badge_jalon = 'badge red'

            elif diff_jalon <= 3:
                badge_jalon = "Urgent"
                couleur_badge_jalon = 'badge orange'

            else:
                badge_jalon = "En cours"
                couleur_badge_jalon = 'badge green'

    return render_template(
        'Accueil.html',
        prenom=current_user.prenom,
        projet=projet_urgent,
        client=client_recent,
        jalon_actuel=jalon_actuel_titre,
        date_limite_jalon=date_limite_jalon.strftime('%d/%m/%Y') if date_limite_jalon else "N/A",
        badge_jalon=badge_jalon,
        couleur_badge=couleur_badge_jalon,      
        badge_projet=badge_projet,               
        couleur_badge_projet=couleur_badge_projet,
        jalon=jalon_actuel_obj,
        projets_utilisateur=projets_utilisateur,
    )


@app.route("/projets/<int:projet_id>")
@login_required
def afficherProjet_depuis_Accueil(projet_id):
    projet = Projets.query.get_or_404(projet_id)
    form_upload = UploadDocForm()
    return render_template("ProfileProjet.html", 
                           projet=projet, 
                           date=date.today(), 
                           upload_form=form_upload)


@app.route('/projets')
@login_required
def projets():
    liste_projets = Projets.query.all() # On récupère tous les projets

    for projet in liste_projets:
        total = len(projet.jalons)
        if total > 0:
            termines = len([j for j in projet.jalons if j.validation])
            projet.pourcentage = int((termines / total) * 100) # Déterminer le pourcentage de complétion de chacun
        else:
            projet.pourcentage = 0

    return render_template('Projets.html', projets = liste_projets)

@app.route("/projets/<int:projet_id>")
@login_required
def afficherProjet(projet_id):
    projet = Projets.query.filter_by(id = projet_id).first()

    form_upload = UploadDocForm()

    return render_template("ProfileProjet.html", projet=projet, date=date.today(), upload_form=form_upload)

@app.route('/projet/<int:projet_id>/jalon', methods=['GET', 'POST'])
@app.route('/projet/<int:projet_id>/jalon/<int:jalon_id>', methods=['GET', 'POST'])
@login_required
def gestion_jalon(projet_id, jalon_id=None):
    projet = Projets.query.get_or_404(projet_id)
    jalon = Jalons.query.get(jalon_id) if jalon_id else None
    
    form = JalonForm(obj=jalon)
    
    if form.validate_on_submit():
        if not jalon:
            # AJOUT : Le nouvel ID sera automatiquement le plus grand (dernier dans l'ordre)
            jalon = Jalons(idProjet=projet.id, idCreateur=current_user.id)
        
        form.populate_obj(jalon)
        jalon.echeance = form.echeance.data
        nbjalons = len(projet.jalons)
        jalon.idInterne = nbjalons+1 #On le place d'office en dernier
        
        db.session.add(jalon)
        db.session.commit()
        return redirect(url_for('afficherProjet', projet_id=projet.id))

    return render_template('ModifierJalon.html', form=form, projet=projet, edit_mode=bool(jalon))


@app.route('/jalon/ordonner/<int:jalon_id>/<direction>')
@login_required
def ordonner_jalon(jalon_id, direction):
    jalon_actuel = Jalons.query.get_or_404(jalon_id)
    projet_id = jalon_actuel.idProjet
    
    # Trouver le jalon avec lequel on va échanger
    if direction == 'up':
        # On cherche le jalon qui a l'idInterne juste en dessous 
        jalon_cible = Jalons.query.filter_by(idProjet=projet_id)\
            .filter(Jalons.idInterne < jalon_actuel.idInterne)\
            .order_by(Jalons.idInterne.desc()).first()
    else:
        # On cherche le jalon qui a l'idInterne juste au dessus
        jalon_cible = Jalons.query.filter_by(idProjet=projet_id)\
            .filter(Jalons.idInterne > jalon_actuel.idInterne)\
            .order_by(Jalons.idInterne.asc()).first()

    # Si on a trouvé un voisin, on échange les idInterne
    if jalon_cible:
        temp_ordre = jalon_actuel.idInterne
        jalon_actuel.idInterne = jalon_cible.idInterne
        jalon_cible.idInterne = temp_ordre
        db.session.commit()
        flash("Ordre mis à jour !", "success")
    
    return redirect(url_for('afficherProjet', projet_id=projet_id))

@app.route('/jalon/valider/<int:jalon_id>', methods=['POST'])
@login_required
def valider_jalon(jalon_id):
    jalon = Jalons.query.get_or_404(jalon_id)
    
    # On inverse l'état actuel (True -> False ou False -> True)
    jalon.validation = not jalon.validation
    db.session.commit()
    
    return redirect(url_for('afficherProjet', projet_id=jalon.idProjet))


@app.route('/jalon/supprimer/<int:jalon_id>', methods=['POST'])
@login_required
def supprimer_jalon(jalon_id):
    jalon = Jalons.query.get_or_404(jalon_id)
    p_id = jalon.idProjet # Pour rediriger vers la bonne page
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

    domaines = ['dev_web', 'cyber', 'ia', 'data', 'infra', 'mobile']

    if form.validate_on_submit():
        nouveau_projet = Projets(
            titre=form.titre.data,
            descript=form.description.data,
            commanditaire=int(form.commanditaire.data),
            chefDeProjet=int(form.chefDeProjet.data)
        )
        db.session.add(nouveau_projet)

        nouveau_jalon = Jalons(
            idInterne=1,
            titre="Projet terminé",
            descript="Jalon final qui signe la complétion du projet",
            echeance=form.echeance.data,
            idCreateur=int(form.chefDeProjet.data),
            projet=nouveau_projet
        )
        db.session.add(nouveau_jalon)
        for domaine in domaines:
            nouveau_domaine = Domaines(
                projet=nouveau_projet,
                domaine=domaine,
                niveau=getattr(form, domaine).data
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


        for domaine in ['dev_web', 'cyber', 'ia', 'data', 'infra', 'mobile']:
            nouveau_domaine = Domaines(
                projet=projet,
                domaine=domaine,
                niveau=getattr(form, domaine).data
        )
        db.session.add(nouveau_domaine)

        db.session.commit()
        flash('Projet mis à jour !', 'success')
        return redirect(url_for('afficherProjet', projet_id=projet.id))

    # Au premier chargement, on coche manuellement les intervenants et domaines actuels
    if request.method == 'GET':
        domaines = projet.domaines

        niveaux_map = {d.domaine: d.niveau for d in domaines}
    
        liste_codes = ['dev_web', 'cyber', 'ia', 'data', 'infra', 'mobile']
        
        for code in liste_codes:
            # On assigne la valeur trouvée, ou 0 si le domaine n'était pas renseigné
            if hasattr(form, code):
                getattr(form, code).data = niveaux_map.get(code, 0)

        form.intervenants.data = [str(a.idIntervenant) for a in Autorisations.query.filter_by(idProjet=projet.id).all()]
        form.commanditaire.data = str(projet.commanditaire)
        form.description.data = projet.descript
        form.chefDeProjet.data = projet.chefDeProjet
        form.echeance.data = projet.jalons[-1].echeance

    return render_template('CreerProjet.html', form=form, edit_mode=True)

@app.route('/upload/<string:type_entite>/<int:entite_id>', methods=['POST'])
@login_required
def upload_universel(type_entite, entite_id):
    form = UploadDocForm()
    
    if form.validate_on_submit():
        file = form.document.data
        filename = secure_filename(file.filename)
        # Nom unique pour éviter les collisions entre types d'entités
        unique_name = f"{type_entite}_{entite_id}_{filename}"
        
        # Sauvegarde physique
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_name))
        
        # Création du document avec le lien approprié
        nouveau_doc = Documents(
            titre=filename,
            lien=unique_name,
            dateAjout=date.today()
        )

        # On lie le document dynamiquement selon le type
        if type_entite == 'membre':
            nouveau_doc.idMembre = entite_id
        elif type_entite == 'intervenant':
            nouveau_doc.idIntervenant = entite_id
        elif type_entite == 'client':
            nouveau_doc.idClient = entite_id
        elif type_entite == 'projet':
            nouveau_doc.idProjet = entite_id

        db.session.add(nouveau_doc)
        db.session.commit()
        flash(f'Document ajouté au {type_entite} !', 'success')

    # Redirection dynamique vers la page d'où l'on vient
    return redirect(request.referrer)

@app.route('/document/supprimer/<int:doc_id>', methods=['POST'])
@login_required
def supprimer_doc(doc_id):
    document = Documents.query.get_or_404(doc_id)
    try:
        chemin_fichier = os.path.join(app.config['UPLOAD_FOLDER'], document.lien)
        
        if os.path.exists(chemin_fichier):
            os.remove(chemin_fichier)
            
        db.session.delete(document)
        db.session.commit()
        
        flash('Document supprimé avec succès.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erreur lors de la suppression : {str(e)}', 'danger')

    return redirect(request.referrer or url_for('accueil'))
################################################
#                    Clients                   #
################################################



from flask import Flask, render_template, redirect, url_for, request, session, flash, jsonify, send_from_directory
import sqlite3
from models import Projets, Intervenants, Autorisations, Jalons, Members, Clients, Domaines, Specialisations, DocsProjets, DocsMembers, DocsIntervenants, DomainesMembers, Documents
from models.user import User
from forms import NouveauProjetForm, JalonForm, UploadDocForm
from database import db
from datetime import date, datetime
import os
from flask_login import login_user, logout_user, login_required, current_user
from app import app, db, login_manager
from werkzeug.utils import secure_filename

# AJOUTS POUR FORCER LE RECHARGEMENT DES TEMPLATES 
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0







################################################
#                    Clients                   #
################################################



@app.route('/clients')
@login_required
def clients():
    conn = sqlite3.connect(BDD)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # 1. Les 2 derniers clients (déjà présent)
    cursor.execute("SELECT * FROM clients ORDER BY id DESC LIMIT 2")
    liste_clients = cursor.fetchall()
    
    # 2. Les stats (déjà présent)
    cursor.execute("SELECT COUNT(*) as total FROM clients")
    val_total = cursor.fetchone()['total']
    cursor.execute("SELECT COUNT(*) as actifs FROM clients") 
    val_actifs = cursor.fetchone()['actifs']
    
    conn.close()

    # --- NOUVEAU : Récupération des 2 projets récents globaux ---
    # On récupère les projets et on joint le client pour afficher le nom de l'entreprise
    projets_recents = Projets.query.order_by(Projets.id.desc()).limit(2).all()
    
    return render_template('Clients.html', 
                           clients=liste_clients, 
                           total=val_total, 
                           actifs=val_actifs,
                           projets_recents=projets_recents) # On envoie les projets au HTML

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


@app.route('/delete-single-client/<int:client_id>', methods=['POST'])
@login_required
def delete_single_client(client_id):
    conn = sqlite3.connect(BDD)
    cursor = conn.cursor()
    
    try:
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.execute("DELETE FROM projets WHERE commanditaire = ?", (client_id,))
        cursor.execute("DELETE FROM clients WHERE id = ?", (client_id,))
        conn.commit()
        print(f"Succès : Le client {client_id} et ses projets ont été supprimés.")
    except Exception as e:
        print(f"Erreur lors de la suppression : {e}")
        conn.rollback()
    finally:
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

@app.route('/modifier_client/<int:client_id>', methods=['POST'])
@login_required
def modifier_client(client_id):
    entreprise = request.form.get('entreprise')
    prenom = request.form.get('prenom')
    nom = request.form.get('nom')
    email = request.form.get('email')
    tel = request.form.get('tel')

    conn = sqlite3.connect(BDD)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE clients 
        SET entreprise = ?, prenom = ?, nom = ?, email = ?, tel = ?
        WHERE id = ?
    ''', (entreprise, prenom, nom, email, tel, client_id))
    conn.commit()
    conn.close()
    
    return redirect(url_for('afficher_profil_client', client_id=client_id))


@app.route('/client/<int:client_id>')
@login_required
def afficher_profil_client(client_id):
    conn = sqlite3.connect(BDD)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # 1. Infos du client
    cursor.execute("SELECT * FROM clients WHERE id = ?", (client_id,))
    client = cursor.fetchone()
    
    # 2. Projets
    cursor.execute("SELECT id, titre, descript FROM projets WHERE commanditaire = ?", (client_id,))
    projets_client = cursor.fetchall()

    # 3. Intervenants
    cursor.execute("SELECT id, prenom, nom FROM intervenants ORDER BY nom ASC")
    tous_les_intervenants = cursor.fetchall()

    # 4. HISTORIQUE AVEC DATE FORMATÉE ET TRI
    cursor.execute('''
        SELECT c.*, 
               strftime('%d/%m/%Y %H:%M', c.date_crea) as date_fr,
               i.prenom as i_prenom, 
               i.nom as i_nom 
        FROM communications c
        JOIN intervenants i ON c.intervenant_id = i.id
        WHERE c.client_id = ?
        ORDER BY c.date_crea DESC 
    ''', (client_id,))
    historique_com = cursor.fetchall()
    
    # 5. Documents (MODIFIÉ : "documentsclients")
    cursor.execute("SELECT * FROM documentsclients WHERE client_id = ? ORDER BY date_crea DESC", (client_id,))
    documents = cursor.fetchall()

    # 6. Note utilisateur
    user_note = ""
    if 'user_id' in session:
        cursor.execute("SELECT note FROM members WHERE id = ?", (session['user_id'],))
        res = cursor.fetchone()
        if res:
            user_note = res['note']
    
    conn.close()
    
    if client is None:
        return "Client introuvable", 404
        
    return render_template('ProfilClient.html', 
                           client=client, 
                           projets=projets_client, 
                           intervenants=tous_les_intervenants,
                           communications=historique_com,
                           user_note=user_note,  
                           documents=documents) # Variable python inchangée


@app.route('/ajouter_communication/<int:client_id>', methods=['POST'])
@login_required
def ajouter_communication(client_id):
    type_com = request.form.get('type_com')
    intervenant_id = request.form.get('intervenant_id')
    objet = request.form.get('objet')
    
    # Date format SQL standard pour que les appels se trient correctement
    date_crea = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if type_com and intervenant_id and objet:
        try:
            conn = sqlite3.connect(BDD)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO communications (client_id, intervenant_id, type_com, objet, date_crea)
                VALUES (?, ?, ?, ?, ?)
            ''', (client_id, intervenant_id, type_com, objet, date_crea))
            
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            print(f"Erreur lors de l'insertion : {e}")
            return "Erreur lors de l'enregistrement", 500

    return redirect(url_for('afficher_profil_client', client_id=client_id))


@app.route('/save_note', methods=['POST'])
@login_required
def save_note():
    if 'user_id' not in session:
        return "Non connecté", 403
    
    data = request.get_json()
    nouvelle_note = data.get('note')
    user_id = session['user_id']

    conn = sqlite3.connect(BDD)
    cursor = conn.cursor()
    cursor.execute("UPDATE members SET note = ? WHERE id = ?", (nouvelle_note, user_id))
    conn.commit()
    conn.close()
    
    return {"status": "success"}


# Dossier où seront stockés les vrais fichiers
UPLOAD_FOLDER = 'static/uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


@app.route('/upload_document/<int:client_id>', methods=['POST'])
@login_required
def upload_document(client_id):
    # 1. SÉCURITÉ
    if 'user_id' not in session:
        return redirect(url_for('connexion'))

    if 'file' not in request.files:
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':
        return redirect(request.url)

    if file:
        filename = secure_filename(file.filename)
        extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
        file.save(os.path.join(UPLOAD_FOLDER, filename))
        
        stats = os.stat(os.path.join(UPLOAD_FOLDER, filename))
        taille_mo = f"{round(stats.st_size / (1024 * 1024), 2)} Mo"
        
        date_sql = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        user_id = session['user_id']

        conn = sqlite3.connect(BDD)
        cursor = conn.cursor()
        
        # Table Documents (MODIFIÉ : "documentsclients")
        cursor.execute('''
            INSERT INTO documentsclients (client_id, nom, extension, taille, date_crea)
            VALUES (?, ?, ?, ?, ?)
        ''', (client_id, filename, extension, taille_mo, date_sql))
        
        # Timeline
        cursor.execute('''
            INSERT INTO communications (client_id, type_com, objet, intervenant_id, date_crea)
            VALUES (?, 'Document', ?, ?, ?)
        ''', (client_id, f"Nouveau fichier importé : {filename}", user_id, date_sql))
        
        conn.commit()
        conn.close()
        flash(f"Le fichier '{filename}' a été ajouté !", "success")
        
    return redirect(url_for('afficher_profil_client', client_id=client_id))


@app.route('/download/<filename>')
@login_required
def download_file(filename):
    directory = os.path.join(app.root_path, 'static/uploads')
    return send_from_directory(directory, filename, as_attachment=True)


@app.route('/delete_document/<int:doc_id>')
@login_required
def delete_document(doc_id):
    # 1. SÉCURITÉ
    if 'user_id' not in session:
        return redirect(url_for('connexion'))

    conn = sqlite3.connect(BDD)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # (MODIFIÉ : "documentsclients")
    cursor.execute("SELECT nom, client_id FROM documentsclients WHERE id = ?", (doc_id,))
    doc = cursor.fetchone()
    
    if doc:
        client_id = doc['client_id']
        filename = doc['nom']
        file_path = os.path.join(app.root_path, 'static/uploads', filename)
        
        if os.path.exists(file_path):
            os.remove(file_path)
            
        # (MODIFIÉ : "documentsclients")
        cursor.execute("DELETE FROM documentsclients WHERE id = ?", (doc_id,))
        
        user_id = session['user_id']
        date_sql = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Timeline
        cursor.execute('''
            INSERT INTO communications (client_id, type_com, objet, intervenant_id, date_crea)
            VALUES (?, 'Document', ?, ?, ?)
        ''', (client_id, f"Fichier supprimé : {filename}", user_id, date_sql))
        
        conn.commit()
        flash(f"Le document '{filename}' a été définitivement supprimé.", "danger")
    
    conn.close()
    return redirect(url_for('afficher_profil_client', client_id=client_id))


import io 
import csv
from flask import make_response

@app.route('/export-clients-csv')
@login_required
def export_clients_csv():
    try:
        # 1. Récupération des données via ton modèle SQLAlchemy Clients
        tous_les_clients = Clients.query.all()

        # 2. Création du flux CSV en mémoire
        output = io.StringIO()
        # On utilise le délimiteur ";" très important pour Excel FR
        writer = csv.writer(output, delimiter=';', quoting=csv.QUOTE_MINIMAL)

        # 3. Écriture de l'en-tête (Titres des colonnes)
        writer.writerow(['ID', 'Entreprise', 'Prénom', 'Nom', 'Email'])

        # 4. Remplissage des lignes avec les données des clients
        for client in tous_les_clients:
            writer.writerow([
                client.id,
                client.entreprise,
                client.prenom,
                client.nom,
                client.email
            ])

        # 5. Préparation de la réponse HTTP
        output.seek(0)
        
        # On utilise 'utf-8-sig' pour que Excel reconnaisse les accents (É, è, à...)
        response = make_response(output.getvalue().encode('utf-8-sig'))
        
        # Nom du fichier avec la date du jour pour faire pro
        date_export = datetime.now().strftime("%d-%m-%Y")
        nom_fichier = f"Export_Clients_{date_export}.csv"
        
        response.headers["Content-Disposition"] = f"attachment; filename={nom_fichier}"
        response.headers["Content-type"] = "text/csv; charset=utf-8"
        
        return response

    except Exception as e:
        print(f"Erreur Export CSV : {e}")
        flash("Erreur lors de la génération du CSV.", "danger")
        return redirect(url_for('liste_clients_complete'))

@app.route('/intervenants', methods=['GET', 'POST'])
@login_required
def intervenants():
    conn = sqlite3.connect(BDD)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM intervenants ORDER BY id DESC")
    tous_les_intervenants = cursor.fetchall()

    conn.close()
    return render_template('Intervenants.html', intervenants=tous_les_intervenants)

@app.route('/SupprimerIntervenant/<int:intervenant_id>')
def SupprimerIntervenant(intervenant_id):
    try:
        from specialisations import Specialisations
        Specialisations.query.filter_by(id=intervenant_id).delete()
        db.session.commit()
    except Exception as e:
        print(f"Info: Pas de spécialités à supprimer ou erreur : {e}")
        db.session.rollback()

    conn = sqlite3.connect(BDD)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM intervenants WHERE id = ?", (intervenant_id,))
    conn.commit()
    conn.close()
    
    return redirect(url_for('intervenants'))

@app.route('/ProfilIntervenant/<int:intervenant_id>', methods=['GET'])
def ProfilIntervenant(intervenant_id):
    conn = sqlite3.connect(BDD)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM intervenants WHERE id = ?", (intervenant_id,))
    intervenant = cursor.fetchone()
    conn.close()
    specs = Specialisations.query.filter_by(id=intervenant_id).all()
    
    return render_template('ProfilIntervenant.html', 
                           intervenant=intervenant, 
                           specialisations=specs)

@app.route('/ModifierIntervenant/<int:intervenant_id>', methods=['GET', 'POST'])
def ModifierIntervenant(intervenant_id):
    conn = sqlite3.connect(BDD)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == 'POST':
        username = request.form.get('username')
        nom = request.form.get('nom')
        prenom = request.form.get('prenom')
        email = request.form.get('email')
        mdp = request.form.get('mdp')
        disponible = 1 if request.form.get('disponible') else 0

        if mdp:
            cursor.execute("UPDATE intervenants SET username=?, nom=?, prenom=?, email=?, mdp=?, disponible=? WHERE id=?", 
                           (username, nom, prenom, email, mdp, disponible, intervenant_id))
        else:
            cursor.execute("UPDATE intervenants SET username=?, nom=?, prenom=?, email=?, disponible=? WHERE id=?", 
                           (username, nom, prenom, email, disponible, intervenant_id))

        skills_list = ['IA', 'HTML', 'CSS', 'JAVA', 'Python', 'SQL', 'JS', 'Git']
        for skill in skills_list:
            niveau = request.form.get(f'skill_{skill}')
            if niveau is not None:
                cursor.execute("DELETE FROM specialisations WHERE id = ? AND domaine = ?", (intervenant_id, skill))
                if int(niveau) > 0:
                    cursor.execute("INSERT INTO specialisations (id, domaine, niveau) VALUES (?, ?, ?)", 
                                 (intervenant_id, skill, int(niveau)))
        
        conn.commit()
        conn.close()
        return redirect(url_for('intervenants'))

    cursor.execute("SELECT * FROM intervenants WHERE id = ?", (intervenant_id,))
    intervenant = cursor.fetchone()
    cursor.execute("SELECT domaine, niveau FROM specialisations WHERE id = ?", (intervenant_id,))
    specialisations = cursor.fetchall()
    conn.close()
    
    return render_template('ModifierIntervenant.html', intervenant=intervenant, specialisations=specialisations)

@app.route('/AjouterIntervenants', methods=['GET', 'POST'])
def AjouterIntervenants():
    if request.method == 'POST':
        username = request.form.get('username')
        mdp = request.form.get('mdp')
        nom = request.form.get('nom')
        prenom = request.form.get('prenom')
        email = request.form.get('email')
        disponible = 1 if request.form.get('disponible') else 0

        
        if username and mdp:

            mdp_hache = generate_password_hash(request.form.get('mdp')) #hachage du mdp

            conn = sqlite3.connect(BDD)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO intervenants (username, mdp, nom, prenom, email, disponible)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (username, mdp_hache, nom, prenom, email, disponible))

            conn.commit()
            conn.close()

        return redirect('/intervenants')
    return render_template('AjouterIntervenants.html')


@app.route('/parametres')
@login_required
def parametres():
    return render_template('Parametres.html')

@app.route('/user', methods=['GET', 'POST'])
@login_required
def user():

    # On cherche dans les deux tables
    member = Members.query.filter_by(id=current_user.id).first()
    inter = Intervenants.query.filter_by(id=current_user.id).first()

    # STATUT
    # Si c'est un membre, on prend son statut (Président, Trésorier, etc.)
    # Si c'est un intervenant, on affiche son rôle global (Intervenant)

    if member:
        statut_affiche = member.statut
        email_affiche = member.email

    else:
        statut_affiche = current_user.role  # "Intervenant" (attribut de la classe User)
        email_affiche = inter.email

    L_domaines = [
        ('dev_web', 'Développement Web'),
        ('cyber', 'Cybersécurité'),
        ('ia', 'Intelligence Artificielle'),
        ('data', 'Data Science'),
        ('infra', 'Infrastructure & Cloud'),
        ('mobile', 'Développement Mobile'),
    ]

    # MISE A JOUR DES COMPETENCES
    if request.method == 'POST':

        for domaine_id, _ in L_domaines:
            lvl = request.form.get(f'skill_{domaine_id}')
            if lvl is not None:
                lvl = int(lvl)
                
                if member:
                    # On enregistre dans DomainesMembers pour un membre
                    spec = DomainesMembers.query.filter_by(idMember=member.id, domaine=domaine_id).first()
                    if spec:
                        spec.niveau = lvl
                    else:
                        db.session.add(DomainesMembers(idMember=member.id, domaine=domaine_id, niveau=lvl))
                
                elif inter:
                    # On enregistre dans Specialisations pour un intervenant
                    spec = Specialisations.query.filter_by(id=inter.id, domaine=domaine_id).first()
                    if spec:
                        spec.niveau = lvl
                    else:
                        db.session.add(Specialisations(id=inter.id, domaine=domaine_id, niveau=lvl))
        
        db.session.commit()
        flash("Compétences enregistrées !")
        return redirect(url_for('user'))

    # RÉCUPÉRATION DES COMPÉTENCES POUR L'AFFICHAGE
    user_skills = {}

    if member:
        specs = DomainesMembers.query.filter_by(idMember=member.id).all()
        user_skills = {s.domaine: s.niveau for s in specs}

    elif inter:
        specs = Specialisations.query.filter_by(id=inter.id).all()
        user_skills = {s.domaine: s.niveau for s in specs}

    return render_template('User.html',
                           prenom=current_user.prenom,
                           nom=current_user.nom,
                           email=email_affiche,
                           statut=statut_affiche,
                           liste_domaines=L_domaines,
                           user_skills=user_skills)


@app.route('/intervenant', methods=['GET', 'POST'])
def gestion_intervenants():
    afficher_formulaire = False

    if request.method == 'POST':
        username = request.form.get('username')
        mdp = request.form.get('mdp')
        nom = request.form.get('nom')
        prenom = request.form.get('prenom')
        email = request.form.get('email')
        disponible = True if request.form.get('disponible') else False

        if username and mdp:  # obligatoire
            nouvel_intervenant = Intervenants(
                username=username,
                mdp=mdp,
                nom=nom,
                prenom=prenom,
                email=email,
                disponible=disponible
            )
            db.session.add(nouvel_intervenant)
            db.session.commit()

        return redirect('/intervenant')

    if request.args.get('action') == 'ajouter':
        afficher_formulaire = True

    intervenants = Intervenants.query.all()
    return render_template('intervenant.html',
                           intervenants=intervenants,
                           afficher_formulaire=afficher_formulaire)

@app.route('/matching-hub')
@login_required
def matching_hub():
    # On récupère tous les intervenants pour le premier choix
    intervenants = Intervenants.query.order_by(Intervenants.nom).all()
    
    # On récupère seulement les projets non terminés pour le deuxième choix
    projets_actifs = Projets.query.filter(Projets.dateFin == None).all()
    
    return render_template('MatchingHub.html', 
                           intervenants=intervenants, 
                           projets=projets_actifs)

# --- SENS A : Intervenant cherche Projets ---
@app.route('/matching/intervenant/<int:id_id>')
@login_required
def matching_intervenant(id_id):
    intervenant = Intervenants.query.get_or_404(id_id)
    comp_interv = {s.domaine: s.niveau for s in intervenant.specialisations}
    
    # Exclusion et filtrage
    deja_pris = [a.idProjet for a in Autorisations.query.filter_by(idIntervenant=id_id).all()]
    projets = Projets.query.filter(Projets.dateFin == None, ~Projets.id.in_(deja_pris)).all()
    
    results = []
    for p in projets:
        score = sum(comp_interv.get(d.domaine, 0) * d.niveau for d in p.domaines)
        if score > 0:
            results.append({
                'obj': p, # L'objet trouvé est un Projet
                'score': score,
                'titre': p.titre,
                'sous_titre': p.commanditaire,
                'tags': [{'code': d.domaine, 'niv': d.niveau, 'match': d.domaine in comp_interv} for d in p.domaines],
                'route_assign': url_for('assigner', p_id=p.id, i_id=intervenant.id)
            })
    
    return render_template('Matching.html', type='projet', source=intervenant, results=sorted(results, key=lambda x: x['score'], reverse=True))

# --- SENS B : Projet cherche Intervenants ---
@app.route('/matching/projet/<int:p_id>')
@login_required
def matching_projet(p_id):
    projet = Projets.query.get_or_404(p_id)
    besoins = {d.domaine: d.niveau for d in projet.domaines}
    
    deja_presents = [a.idIntervenant for a in Autorisations.query.filter_by(idProjet=p_id).all()]
    candidats = Intervenants.query.filter(~Intervenants.id.in_(deja_presents)).all()
    
    results = []
    for c in candidats:
        specialisations = {s.domaine: s.niveau for s in c.specialisations}
        score = sum(specialisations.get(code, 0) * niv_req for code, niv_req in besoins.items())
        if score > 0:
            results.append({
                'obj': c, # L'objet trouvé est un Intervenant
                'score': score,
                'titre': f"{c.nom} {c.prenom}",
                'sous_titre': "Intervenant externe",
                'tags': [{'code': s.domaine, 'niv': s.niveau, 'match': s.domaine in besoins} for s in c.specialisations],
                'route_assign': url_for('assigner', p_id=projet.id, i_id=c.id)
            })
            
    return render_template('Matching.html', type='intervenant', source=projet, results=sorted(results, key=lambda x: x['score'], reverse=True))

@app.route('/assigner/<int:p_id>/<int:i_id>', methods=['POST'])
@login_required
def assigner(p_id, i_id):
    nouvelle_auth = Autorisations(idProjet=p_id, idIntervenant=i_id)
    db.session.add(nouvelle_auth)
    db.session.commit()
    flash("L'intervenant a été assigné avec succès !")
    return redirect(url_for('matching_hub'))

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(403)
def unauthorized_page(e):
    return render_template('403.html'), 403

@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500
