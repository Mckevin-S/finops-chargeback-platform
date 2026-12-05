CREATE TABLE centre_cout (
    code        VARCHAR(40) PRIMARY KEY CHECK (code ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'),
    libelle     VARCHAR(120) NOT NULL,
    metier      VARCHAR(80)  NOT NULL,
    code_parent VARCHAR(40) REFERENCES centre_cout (code),
    CHECK (code_parent IS NULL OR code_parent <> code)
);

CREATE TABLE budget (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code_centre  VARCHAR(40)    NOT NULL REFERENCES centre_cout (code),
    mois         VARCHAR(7)     NOT NULL CHECK (mois ~ '^\d{4}-(0[1-9]|1[0-2])$'),
    montant      NUMERIC(14, 2) NOT NULL CHECK (montant > 0),
    seuil_alerte INTEGER        NOT NULL CHECK (seuil_alerte BETWEEN 50 AND 100),
    CONSTRAINT uk_budget_centre_mois UNIQUE (code_centre, mois)
);

CREATE TABLE regle_refacturation (
    code_ressource VARCHAR(60) PRIMARY KEY,
    description    VARCHAR(300)
);

CREATE TABLE quote_part (
    code_ressource VARCHAR(60)   NOT NULL REFERENCES regle_refacturation (code_ressource) ON DELETE CASCADE,
    rang           INTEGER       NOT NULL,
    code_centre    VARCHAR(40)   NOT NULL REFERENCES centre_cout (code),
    pourcentage    NUMERIC(5, 2) NOT NULL CHECK (pourcentage > 0 AND pourcentage <= 100),
    PRIMARY KEY (code_ressource, rang)
);
