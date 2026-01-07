from models import Projets, Jalons, Domaines, Autorisations, Members, Clients, Intervenants
from database import db

def test_creation_projet_complet(auth_client, app):
    """
    Simule la soumission du formulaire 'Créer Projet' et vérifie TOUS les effets de bord
    """
    with app.app_context():
        # Préparation des données pour les menus déroulants (Foreign Keys)
        c = Clients(id=1, nom="C", entreprise="Corp", email="c@c.com")
        i = Intervenants(id=1, username="dev", mdp="x", nom="Dev", prenom="D", email="d@d.com")
        # Le membre chef de projet est déjà créé par auth_client (id=1 généralement)
        db.session.add_all([c, i])
        db.session.commit()

    # Données du formulaire (mimique ce que le navigateur envoie)
    data = {
        'titre': 'Super Projet Test',
        'description': 'Description détaillée',
        'commanditaire': '1',
        'chefDeProjet': '1',
        'echeance': '2030-12-31',
        'intervenants': ['1'], # Liste d'IDs
        # Niveaux de domaines
        'dev_web': '5',
        'cyber': '0',
        'ia': '2',
        'data': '0',
        'infra': '1',
        'mobile': '0'
    }

    # Soumission
    response = auth_client.post('/projets/creer_projet', data=data, follow_redirects=True)
    
    # 1. Vérifier qu'il n'y a pas d'erreur 500 et qu'on est redirigé (message flash success)
    assert response.status_code == 200

    with app.app_context():
        # 2. Vérifier que le projet est en BDD
        projet = Projets.query.filter_by(titre='Super Projet Test').first()
        assert projet is not None
        
        # 3. Vérifier la création automatique du Jalon 1
        assert len(projet.jalons) == 1
        assert projet.jalons[0].titre == "Projet terminé"
        
        # 4. Vérifier l'enregistrement des domaines
        domaines = Domaines.query.filter_by(idProjet=projet.id).all()
        # On a envoyé 6 domaines, on doit en retrouver 6
        assert len(domaines) == 6
        # Vérifions que 'dev_web' est bien à 5
        d_web = Domaines.query.filter_by(idProjet=projet.id, domaine='dev_web').first()
        assert d_web.niveau == 5
        
        # 5. Vérifier l'autorisation de l'intervenant
        auth = Autorisations.query.filter_by(idProjet=projet.id).first()
        assert auth.idIntervenant == 1

def test_cycle_vie_complet_projet_jalons(auth_client, app):
    """
    Test complet du scénario : 
    1. Création Projet 
    2. Ajout Jalon 
    3. Réorganisation
    4. Validation 
    5. Suppression Jalon 
    6. Suppression Projet
    """
    
    # --- ETAPE 0 : PRÉPARATION DES DONNÉES ---
    with app.app_context():
        # Création des dépendances nécessaires (Client, Intervenant)
        # Note : auth_client a déjà créé le membre 'chef de projet' (id=1)
        client_db = Clients(id=1, nom="Dupont", entreprise="Tech Corp", email="test@tech.com")
        inter_db = Intervenants(id=1, username="dev_backend", mdp="x", nom="Dev", prenom="Back", email="dev@test.com")
        db.session.add_all([client_db, inter_db])
        db.session.commit()

    # --- ETAPE 1 : CRÉATION DU PROJET ---
    data_projet = {
        'titre': 'Projet Cycle Complet',
        'description': 'Test integration',
        'commanditaire': '1',
        'chefDeProjet': '1',
        'echeance': '2030-01-01',
        'intervenants': ['1'],
        # Niveaux obligatoires pour les domaines
        'dev_web': '1', 'cyber': '0', 'ia': '0', 'data': '0', 'infra': '0', 'mobile': '0'
    }
    auth_client.post('/projets/creer_projet', data=data_projet, follow_redirects=True)

    with app.app_context():
        projet = Projets.query.filter_by(titre='Projet Cycle Complet').first()
        assert projet is not None
        projet_id = projet.id
        # Vérifions qu'il y a 1 jalon par défaut ("Projet terminé")
        assert len(projet.jalons) == 1
        jalon_defaut = projet.jalons[0]
        jalon_defaut_id = jalon_defaut.id
        assert jalon_defaut.idInterne == 1

    # --- ETAPE 2 : AJOUT D'UN NOUVEAU JALON ---
    data_jalon = {
        'titre': 'Jalon Intermédiaire',
        'descript': 'Phase 1',
        'echeance': '2025-06-01'
    }
    auth_client.post(f'/projet/{projet_id}/jalon', data=data_jalon, follow_redirects=True)

    with app.app_context():
        # On recharge le projet pour voir les mises à jour
        projet = db.session.get(Projets, projet_id)
        assert len(projet.jalons) == 2
        
        # Récupération des objets jalons
        # Normalement : Jalon Défaut (idInterne=1) et Jalon Intermédiaire (idInterne=2)
        j_nouveau = Jalons.query.filter_by(titre='Jalon Intermédiaire').first()
        j_defaut = db.session.get(Jalons, jalon_defaut_id)
        
        assert j_nouveau is not None
        assert j_nouveau.idInterne == 2
        j_nouveau_id = j_nouveau.id

    # --- ETAPE 3 : ÉCHANGE DE PLACE (SWAP) ---
    # On monte le Jalon 2 (Nouveau) vers le haut. Il doit devenir idInterne=1
    auth_client.get(f'/jalon/ordonner/{j_nouveau_id}/up', follow_redirects=True)

    with app.app_context():
        # Re-vérification des positions
        j_nouveau = db.session.get(Jalons, j_nouveau_id)
        j_defaut = db.session.get(Jalons, jalon_defaut_id)
        
        # Le nouveau est passé premier ?
        assert j_nouveau.idInterne == 1
        # L'ancien est passé deuxième ?
        assert j_defaut.idInterne == 2

    # --- ETAPE 4 : VALIDATION D'UN JALON ---
    # On valide le jalon 'Nouveau'
    auth_client.post(f'/jalon/valider/{j_nouveau_id}', follow_redirects=True)

    with app.app_context():
        j_nouveau = db.session.get(Jalons, j_nouveau_id)
        assert j_nouveau.validation is True

    # --- ETAPE 5 : SUPPRESSION D'UN JALON ---
    # On supprime le jalon par défaut (l'ancien)
    auth_client.post(f'/jalon/supprimer/{jalon_defaut_id}', follow_redirects=True)

    with app.app_context():
        # Il ne doit rester qu'un seul jalon
        count = Jalons.query.filter_by(idProjet=projet_id).count()
        assert count == 1
        # Vérifions que celui qui reste est bien le "Nouveau"
        restant = Jalons.query.filter_by(idProjet=projet_id).first()
        assert restant.id == j_nouveau_id

    # --- ETAPE 6 : SUPPRESSION DU PROJET ---
    auth_client.post(f'/projet/supprimer/{projet_id}', follow_redirects=True)

    with app.app_context():
        # Le projet ne doit plus exister
        assert Projets.query.get(projet_id) is None
        # Le dernier jalon doit avoir disparu (Cascade delete)
        assert Jalons.query.get(j_nouveau_id) is None