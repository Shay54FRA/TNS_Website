from flask import render_template, request
from database import db
from routes import app # importation de l'application
import sqlite3
from models import Members, Intervenants, Projets, Clients, Jalons, Specialisations, Autorisations

app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///database.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False



# BDD.init_app(app)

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

db.init_app(app)

def doublon(objet, classe):
    doublon = classe.query.filter_by(
        id = objet.id
    ).first()
    if doublon:
        return True
    return False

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

    members_to_add = [
        ("admin", "1234"),
        ("NathNath", "1234", "Lefebvre", "Nathan", "nathan.lefebvre@telecomnancy.net", "0611317475", "Président"),
        ("GregZeRatz", "1234", "Durin", "Grégoire", "gregoire.durin@telecomnancy.net", "0607080910", "Membre"),
        ("CamChaude", "1234", "Chaumont", "Camille", "camille.chaumont@telecomnancy.net", "0769696969", "Trésorier"),
        ("Malox", "1234", "Lattuada", "Aimé", "aimé.lattuada@telecomnancy.net", "0678910110", "Membret")
    ]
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

    projets_to_add = [Projets(id = 1, titre = "Test", descript = "c'est vraiment un test", commanditaire = 1, chefDeProjet = 1)]
    members_to_add = [Members(id = 1, username = "admin", mdp = "1234")]
    for projet in projets_to_add:
        if not doublon(projet, Projets):
            db.session.add(projet)
            db.session.commit()

# BASE DE DONNEES (reste ici car utilisé par la fonction connexion)
BDD = "database.db"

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
            return render_template('Accueil.html')  # si tout est bon on va sur la page d'accueil
        
        else:
            error = 'Identifiant ou mot de passe incorrect.'
    
    return render_template('Connexion.html', error=error)


if __name__ == '__main__':
    app.run(debug=True)
