def test_accueil_sans_login(client):
    """Doit rediriger vers la page de connexion si pas connecté"""
    response = client.get('/accueil')
    assert response.status_code == 302 # Redirection
    assert b"Redirecting" in response.data

def test_accueil_avec_login(auth_client):
    """Doit afficher la page d'accueil si connecté"""
    response = auth_client.get('/accueil')
    assert response.status_code == 200
    # On vérifie qu'un bout de texte de ton HTML est présent
    assert b"Bienvenue" in response.data or b"Projet" in response.data

def test_page_404(client):
    response = client.get('/cette-page-n-existe-pas')
    assert response.status_code == 404