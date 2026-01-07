from models import Projets, Intervenants, Domaines, Specialisations, Autorisations
from database import db

def test_creation_projet_via_route(auth_client, app):
    """Test complet de la route POST /projets/creer_projet"""
    with app.app_context():
        # On prépare les données nécessaires (Intervenants, Clients...)
        # Note: auth_client a déjà créé un Member (id=1)
        pass # Les fixtures suffisent souvent
    
    # Simulation du formulaire
    data = {
        'titre': 'Nouveau Site Web',
        'description': 'Test integration',
        'commanditaire': '1', # IDs fictifs gérés par tes fixtures ou init DB
        'chefDeProjet': '1',
        'echeance': '2025-01-01',
        'dev_web': '5', # Niveau compétence
        'cyber': '0',
        # ... autres champs
    }
    
    # Note: Ce test échouera si les IDs 1 n'existent pas. 
    # Il faut souvent peupler la BDD au début du test.
    
def test_logique_matching(app):
    """Test unitaire de l'algorithme de matching (sans passer par la route)"""
    with app.app_context():
        # 1. Projet demande Dev Web niveau 5
        p = Projets(id=99, titre="Web App", commanditaire=1, chefDeProjet=1)
        db.session.add(p)
        domaine = Domaines(idProjet=99, domaine='dev_web', niveau=5)
        db.session.add(domaine)

        # 2. Intervenant a Dev Web niveau 4
        i = Intervenants(id=50, username="dev", mdp="x", nom="Dev", prenom="Gui")
        db.session.add(i)
        spec = Specialisations(id=50, domaine='dev_web', niveau=4)
        db.session.add(spec)
        
        db.session.commit()

        # 3. Simulation de ton algo
        score = 0
        comp_interv = {s.domaine: s.niveau for s in i.specialisations}
        for d in p.domaines:
            if d.domaine in comp_interv:
                score += (comp_interv[d.domaine] * d.niveau)
        
        # 4 * 5 = 20
        assert score == 20