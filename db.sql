CREATE TABLE IF NOT EXISTS members (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(40) UNIQUE NOT NULL,
    mdp VARCHAR(128) NOT NULL,
    nom VARCHAR(40),
    prenom VARCHAR(40),
    email VARCHAR(120),
    statut VARCHAR(20) --Chef de projet/(rôle au sein de TNS)
);

INSERT OR IGNORE INTO members (id,username,mdp) VALUES (1,'admin',1234);
INSERT OR IGNORE INTO members (id,username,mdp,nom,prenom,email) VALUES (2,'camcam','mdp','Chaumont','Camille','camille@tns.fr');

CREATE TABLE IF NOT EXISTS intervenants (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(40) UNIQUE NOT NULL,
    mdp VARCHAR(128) NOT NULL,
    nom VARCHAR(40) NOT NULL,
    prenom VARCHAR(40) NOT NULL,
    email VARCHAR(120),
    disponible BOOLEAN -- Si la personne peut être assigné à un nouveau projet
);

CREATE TABLE IF NOT EXISTS clients (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    nom VARCHAR(40) NOT NULL,
    prenom VARCHAR(40) NOT NULL,
    email VARCHAR(120) NOT NULL,
    tel VARCHAR(10),
    entreprise VARCHAR(40)
);

CREATE TABLE IF NOT EXISTS projets (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    nom VARCHAR(80) NOT NULL,
    descript VARCHAR(1000),
    commanditaire INTEGER NOT NULL REFERENCES clients(id),
    chefDeProjet INTEGER NOT NULL REFERENCES members(id),
    dateDebut DATE NOT NULL,
    dateFin DATE
);

CREATE TABLE IF NOT EXISTS jalons (
    id INTEGER NOT NULL,
    titre VARCHAR(40) NOT NULL,
    descript VARCHAR(251),
    idProjet INTEGER NOT NULL REFERENCES projets(id),
    idCreateur INTEGER REFERENCES members(id),
    PRIMARY KEY (id, idProjet)
);

CREATE TABLE IF NOT EXISTS specialisations ( --Permettre aux intervenants de renseigner leurs domaines de spécialisation (Front-End/Back-End/Python/Javascript/IA/SQL/...)
    idIntervenant INTEGER NOT NULL REFERENCES intervenants(id),
    domaine VARCHAR(30)
);

CREATE TABLE IF NOT EXISTS autorisations (
    idIntervenant INTEGER NOT NULL REFERENCES intervenants(id),
    idProjet INTEGER NOT NULL REFERENCES projets(id)
);;

