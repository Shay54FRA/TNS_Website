CREATE TABLE members (
    id SERIAL NOT NULL PRIMARY KEY,
    username VARCHAR(40) UNIQUE NOT NULL,
    mdp VARCHAR(128) NOT NULL,
    nom VARCHAR(40),
    prenom VARCHAR(40),
    email VARCHAR(120),
    statut VARCHAR(20) --Chef de projet/(rôle au sein de TNS)
);

INSERT INTO members (username,mdp) VALUES ("admin",1234);

CREATE TABLE intervenants (
    id SERIAL NOT NULL PRIMARY KEY,
    username VARCHAR(40) UNIQUE NOT NULL,
    mdp VARCHAR(128) NOT NULL,
    nom VARCHAR(40) NOT NULL,
    prenom VARCHAR(40) NOT NULL,
    email VARCHAR(120),
    disponible BOOLEAN -- Si la personne peut être assigné à un nouveau projet
);

CREATE TABLE clients (
    id SERIAL NOT NULL PRIMARY KEY,
    nom VARCHAR(40) NOT NULL,
    prenom VARCHAR(40) NOT NULL,
    email VARCHAR(120) NOT NULL,
    tel VARCHAR(10)
    entreprise VARCHAR(40)
);

CREATE TABLE projets (
    id SERIAL NOT NULL PRIMARY KEY,
    nom VARCHAR(80) NOT NULL,
    descript VARCHAR(1000),
    commanditaire SERIAL NOT NULL REFERENCES clients(id),
    chefDeProjet SERIAL NOT NULL REFERENCES members(id),
    dateDebut DATE NOT NULL,
    dateFin DATE
);

CREATE TABLE jalons (
    id INTEGER NOT NULL,
    titre VARCHAR(40) NOT NULL,
    descript VARCHAR(251),
    idProjet SERIAL NOT NULL REFERENCES projets(id)
    idCreateur SERIAL REFERENCES members(id)
);

ALTER TABLE jalons (
    ADD CONSTRAINT cléPrimaireJalons PRIMARY KEY (id,idProjet)
);

CREATE TABLE specialisations ( --Permettre aux intervenants de renseigner leurs domaines de spécialisation (Front-End/Back-End/Python/Javascript/IA/SQL/...)
    idIntervenant SERIAL NOT NULL REFERENCES intervenants(id)
    domaine VARCHAR(30)
);

CREATE TABLE autorisations (
    idIntervenant SERIAL NOT NULL REFERENCES intervenants(id)
    idProjet SERIAL NOT NULL REFERENCES projets(id)
);

