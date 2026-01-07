from flask import Flask, render_template, redirect, url_for, request, session, flash
import sqlite3
from models import Projets, Intervenants, Autorisations, Jalons, Members, Clients, Domaines, DocsProjets, DocsMembers, DocsIntervenants, DomainesMembers, Documents
from forms import NouveauProjetForm, JalonForm, UploadDocForm
from database import db
from datetime import date
import os
from werkzeug.utils import secure_filename
from models.specialisations import Specialisations 

BDD = "instance/database.db"
# Création de l'application
app = Flask(__name__)
app.secret_key = 'une_cle_secrete_tres_longue_et_complexe'

@app.route('/accueil')
def accueil():
    prenom_session=session.get('prenom','Utilisateur')
    return render_template('Accueil.html', prenom=prenom_session)

@app.route('/projets')
def projets():
    liste_projets = Projets.query.all()

    for projet in liste_projets:
        total = len(projet.jalons)
        if total > 0:
            termines = len([j for j in projet.jalons if j.validation])
            projet.pourcentage = int((termines / total) * 100)
        else:
            projet.pourcentage = 0

    return render_template('Projets.html', projets = liste_projets)

@app.route("/projets/<int:projet_id>")
def afficherProjet(projet_id):
    projet = Projets.query.filter_by(id = projet_id).first()

    form_upload = UploadDocForm()

    return render_template("ProfileProjet.html", projet=projet, date=date.today(), upload_form=form_upload)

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
        nbjalons = len(projet.jalons)
        jalon.idInterne = nbjalons+1
        
        db.session.add(jalon)
        db.session.commit()
        return redirect(url_for('afficherProjet', projet_id=projet.id))

    return render_template('ModifierJalon.html', form=form, projet=projet, edit_mode=bool(jalon))

@app.route('/jalon/ordonner/<int:jalon_id>/<direction>')
# @login_required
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
# @login_required
def valider_jalon(jalon_id):
    jalon = Jalons.query.get_or_404(jalon_id)
    
    # On inverse l'état actuel (True -> False ou False -> True)
    jalon.validation = not jalon.validation
    db.session.commit()
    
    return redirect(url_for('afficherProjet', projet_id=jalon.idProjet))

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
        for domaine in ['dev_web', 'cyber','ia', 'data', 'infra', 'mobile']:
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
# @login_required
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
    # On suppose que tes routes suivent un schéma logique
    return redirect(request.referrer)

@app.route('/document/supprimer/<int:doc_id>', methods=['POST'])
# @login_required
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

@app.route('/intervenants', methods=['GET', 'POST'])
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

@app.route('/user')
def user():
    return render_template('User.html')