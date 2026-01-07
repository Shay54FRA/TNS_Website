from flask import Flask, render_template, request, session, redirect, url_for
import os
# from extensions import db
from database import db
# from routes import app # importation de l'application
import sqlite3
from models import Members, Intervenants, Projets, Clients, Jalons, Specialisations, Autorisations, DocsIntervenants, DocsMembers, DocsProjets, DomainesMembers, Documents
from werkzeug.utils import secure_filename
from flask_login import LoginManager
UPLOAD_FOLDER = "static/uploads/documents"


# Création de l'application
app = Flask(__name__)
app.secret_key = 'une_cle_secrete_tres_longue_et_complexe'

# Configuration de SQLAlchemy
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///database.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.config['SECRET_KEY'] = 'clé_secrète_pour_formulaires_flask'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

BDD = "instance/database.db"

"""
def init_db():
    # Connexion au fichier de base de données
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Lecture du fichier .sql
    with open('db.sql', 'r') as f:
        sql_script = f.read()
    
    # Exécution de toutes les commandes SQL du fichier
    cursor.executescript(sql_script)
    
    conn.commit()
    conn.close()

init_db()
"""

# Initialisation BDD
db.init_app(app)


# Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'connexion'

with app.app_context():
    db.create_all()

    clients_data = [
        ("Bernard", "Lucas", "l.bernard@techhorizon.fr", "0611223344", "Tech Horizon"),
        ("Dubois", "Clara", "c.dubois@creadesign.com", "0622334455", "CreaDesign"),
        ("Thomas", "Hugo", "h.thomas@buildup.fr", "0788990011", "BuildUp"),
        ("Robert", "Manon", "m.robert@greenpulse.org", "0655667788", "GreenPulse"),
        ("Richard", "Enzo", "e.richard@fastlog.it", "0644332211", "FastLog"),
        ("Petit", "Léa", "l.petit@smartdata.ai", "0144556677", "SmartData"),
        ("Durand", "Nathan", "n.durand@urbanmove.fr", "0699887766", "UrbanMove"),
        ("Leroy", "Camille", "c.leroy@foodlab.be", "0612345678", "FoodLab"),
        ("Moreau", "Louis", "l.moreau@oceanblue.com", "0755443322", "OceanBlue"),
        ("Simon", "Jade", "j.simon@mediastream.fr", "0677889900", "MediaStream"),
        ("Laurent", "Arthur", "a.laurent@cloudsafe.net", "0611112222", "CloudSafe"),
        ("Lefebvre", "Zoé", "z.lefebvre@artisanweb.fr", "0633334444", "ArtisanWeb"),
        ("Michel", "Gabriel", "g.michel@energyfree.com", "0744556677", "EnergyFree"),
        ("Garcia", "Inès", "i.garcia@travelnode.es", "0666778899", "TravelNode"),
        ("David", "Paul", "p.david@healthtrack.ch", "0622114433", "HealthTrack"),
        ("Bertrand", "Sarah", "s.bertrand@luxelife.com", "0699001122", "LuxeLife"),
        ("Roux", "Maxime", "m.roux@gamestudio.io", "0711223355", "GameStudio"),
        ("Vincent", "Alice", "a.vincent@ecofabric.fr", "0688776655", "EcoFabric"),
        ("Fournier", "Théo", "t.fournier@nanotech.com", "0644551122", "NanoTech"),
        ("Morel", "Eva", "e.morel@homestyler.fr", "0733445566", "HomeStyler")
    ]

    members_data = [
        ("admin", "1234", None, None, None, None, "admin"),
        ("NathNath", "1234", "Lefebvre", "Nathan", "nathan.lefebvre@telecomnancy.net", "0611317475", "Président"),
        ("GregZeRatz", "1234", "Durin", "Grégoire", "gregoire.durin@telecomnancy.net", "0607080910", "Membre"),
        ("CamChaude", "1234", "Chaumont", "Camille", "camille.chaumont@telecomnancy.net", "0769696969", "Trésorier"),
        ("Malox", "1234", "Lattuada", "Aimé", "aimé.lattuada@telecomnancy.net", "0678910110", "Membre")
    ]

    intervenants_data = [
        ("JeanMi_Dev", "pass_jm92", "Morel", "Jean-Michel", "jm.morel@freelance.it", True),
        ("Sarah_Creative", "art_design7", "Belkacem", "Sarah", "s.belkacem@studio-pixel.fr", True),
        ("Kevin_Data", "sql_master_1", "Lemoine", "Kevin", "k.lemoine@data-consult.com", False),
        ("Emma_Redac", "pen_paper_22", "Rousseau", "Emma", "e.rousseau@copywriting.fr", True),
        ("Nico_SysAdmin", "linux_root_0", "Girard", "Nicolas", "n.girard@ops-services.net", True),
        ("Clara_UX", "user_first_4", "Martinez", "Clara", "c.martinez@ux-design.es", True),
        ("Antoine_Sec", "cyber_shield", "Lefebvre", "Antoine", "a.lefebvre@security-audit.io", False),
        ("Julie_Fullstack", "js_python_99", "Fontaine", "Julie", "j.fontaine@code-lab.be", True),
        ("Damien_Mobile", "swift_kotlin", "Dubois", "Damien", "d.dubois@app-mobile.ch", True),
        ("Sonia_SEO", "rank_top_1", "Traore", "Sonia", "s.traore@web-marketing.fr", True)
    ]

    projets_data = [
        ("Test", "Juste un test", 1, 1),
        ("Pas un test", "Tout sauf un test", 1, 2),
        ("Projet pas pour moi", "On délègue le travail", 3, 4)
    ]

    jalons_data = [
        (1,"Jalon numéro 1", "Correspond au 1er Jalon du 1er projet", True, 1, 2),
        (2,"Jalon numéro 2", "Correspond au 2eme jalon du 1er projet", False, 1, 2),
        (1,"Jalon numéro 1", "Correspond au 1er jalon du 2eme projet", False, 2, 4),
        (1,"Jalon numéro 1111111111", "Correspond au 1er jalon du 3eme projet", False, 3, 3)
    ]

    autorisations_data = [
        (1,1),
        (1,2),
        (2,1)
    ]

    if Intervenants.query.count() == 0:
        for username, mdp, nom, prenom, email, dispo in intervenants_data:
            nouveau_inter = Intervenants(
                username=username,
                mdp=mdp,
                nom=nom,
                prenom=prenom,
                email=email,
                disponible=dispo
            )
            db.session.add(nouveau_inter)
        
        db.session.commit()
    
    if Members.query.count() == 0:
        for username, mdp, nom, prenom, email, tel, statut in members_data:
            nouveau_member = Members(
                username=username,
                mdp=mdp,
                nom=nom,
                prenom=prenom,
                email=email,
                tel=tel,
                statut=statut
            )
            db.session.add(nouveau_member)
        
        db.session.commit()

    if Clients.query.count() == 0:
        for nom, prenom, email, tel, entreprise in clients_data:
            nouveau_client = Clients(
                nom=nom,
                prenom=prenom,
                email=email,
                tel=tel,
                entreprise=entreprise
            )
            db.session.add(nouveau_client)
        
        db.session.commit()

    if Projets.query.count() == 0:
        for titre, descript, chefDeProjet, commanditaire in projets_data:
            nouveau_projet = Projets(
                titre=titre,
                descript=descript,
                chefDeProjet=chefDeProjet,
                commanditaire=commanditaire
            )
            db.session.add(nouveau_projet)
        
        db.session.commit()
    
    if Jalons.query.count() == 0:
        for id, titre, descript, validation, idProjet, idCreateur in jalons_data:
            nouveau_jalon = Jalons(
                idInterne=id,
                titre=titre,
                descript=descript,
                validation=validation,
                idProjet=idProjet,
                idCreateur=idCreateur
            )
            db.session.add(nouveau_jalon)
        
        db.session.commit()

    if Autorisations.query.count() == 0:
        for idIntervenant, idProjet in autorisations_data:
            nouvelle_autorisation = Autorisations(
                idIntervenant=idIntervenant,
                idProjet=idProjet
            )
            db.session.add(nouvelle_autorisation)
        
        db.session.commit()


# BASE DE DONNEES (reste ici car utilisé par la fonction connexion)
BDD = "instance/database.db"

"""
@app.route('/', methods=['GET','POST'])
def connexion():

    # INITIALISATION :
    error = ''
    
    if request.method == 'POST':  # si on a cliqué sur le bouton pour se connecter

        # RECUPERATION IDENTIFIANT + MDP
        username = request.form['user'] # recuperation depuis input dans balise <form>
        motdepasse = request.form['password']
        
        # CONNEXION A LA BDD
        connexion_db = sqlite3.connect(BDD)

        curseur = connexion_db.cursor() # curseur qui va permettre de parcourir la bdd
        
        # cherche si l'identifiant et le mot de passe sont corrects
        curseur.execute('SELECT * FROM members WHERE username=? AND mdp=?', (username, motdepasse))
        resultat = curseur.fetchone()  # prend la première ligne trouvée, si trouvée -> resultat = True sinon False

        # mais si on voulait avoir toutes les lignes où on a id et mdp -> utiliser méthode fetchall()

        # FERMETURE DE LA BDD
        connexion_db.close()
        
        if resultat:
            # ON ENREGISTRE LES INFOS DANS LA SESSION
            session['username'] = resultat[1] 

        # On récupère le prénom qui est en 5ème position (index 4)
            # On vérifie si resultat[4] n'est pas None
            if resultat[4]:
                session['prenom'] = resultat[4]
            else:
                session['prenom'] = resultat[1] # Par défaut, on prend l'username

            return render_template('Accueil.html',prenom=session['prenom'])  # si tout est bon on va sur la page d'accueil
        
        else:
            error = 'Identifiant ou mot de passe incorrect.'
    
    return render_template('Connexion.html', error=error)
"""

# Importer les routes
from routes import *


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


if __name__ == '__main__':
    app.run(debug=True)

