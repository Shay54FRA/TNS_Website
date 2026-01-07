**README**


**Objectif du site web:**

Plateforme web de gestion de projets, clients et intervenants  
Projet réalisé dans le cadre du module PP2I / PPII – Télécom Nancy

**Description :** 

Cette application web permet de :
- gérer des projets
- gérer des clients
- gérer des intervenants
- suivre des jalons
- gérer des documents
- effectuer un matching compétences ↔ besoins

Le projet est développé en Python (Flask) avec une base de données SQLite.

**Langages utilisés :**

- Python  
- Flask  
- Flask-Login  
- SQLAlchemy  
- SQLite  
- HTML / CSS  
- Jinja2  
- Git  

——————————————————————————————————————————

**Structure du projet :**

├── app.py              # Point d’entrée de l’application

├── routes.py           # Routes Flask

├── models/             # Modèles SQLAlchemy

├── templates/          # Templates HTML (Jinja2)

├── static/             # CSS, images, uploads

├── instance/           # Base de données SQLite

├── requirements.txt    # Dépendances Python

└── README.md


——————————————————————————————————————————

**Installation & lancement :**

_Cloner le projet :_ 

git clone <url-du-depot>
cd groupe-10-les-4-fantastiques


_Activer l’environnement :_

python -m venv venv

source venv/bin/activate   si macOS ou Linux

venv\Scripts\activate      si Windows

pip install -r requirements.txt

_Ouvrir_ http://127.0.0.1:5000

——————————————————————————————————————————

**Connexion :**

login : admin 

mdp : 1234

——————————————————————————————————————————

**Commentaire :**

Le fichier "Base.html" sert de squelette aux autres pages. Via les fonctionnalités de {% block title %} et {% endblock %} et {% block content %}, les autres pages vont utiliser le code de Base.html grâce au {% extends 'Base.html' %} puis en remplissant les balises ci-dessus on peut reprendre directement à partir de là où est placée la balise dans le Base.html. Cela permet d'éviter les copier-coller et de réduire drastiquement la quantité de code dans chaque page pour reproduire à chaque fois la même esthétique de sidebar et topbar

