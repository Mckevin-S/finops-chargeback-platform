# finops-chargeback-platform

Plateforme FinOps de refacturation interne des coûts cloud et de l'usine logicielle aux métiers d'une DSI bancaire : référentiel des centres de coût, budgets, clés de répartition des ressources partagées, puis (lots suivants) import des factures AWS, Azure et GCP, prévisions, alertes et audit des pipelines.

> **État : lot 1 livré** (référentiel et simulation de refacturation). Les lots 2 à 8 sont décrits dans la feuille de route ; ils ne sont pas encore développés.

## Contexte métier

- **Centres de coût** organisés en arbre (5 niveaux au plus, sans cycle, parent obligatoirement existant), chacun rattaché à une ligne métier.
- **Budgets mensuels** par centre, avec un seuil d'alerte (50 à 100 %) : niveau `NORMAL`, `ALERTE` à partir du seuil, `DEPASSEMENT` au-delà de 100 %.
- **Règles de refacturation** d'une ressource partagée (cluster Kubernetes, licence, réseau) : au moins deux centres, sans doublon, somme des quotes-parts exactement égale à 100 %.
- **Répartition au centime près** : chaque part est arrondie au centime inférieur, puis les centimes restants vont aux plus forts restes. La somme refacturée est toujours égale au coût facturé ; c'est vérifié par un test de propriété sur 200 tirages aléatoires.

## Architecture

```
chargeback-api/              Spring Boot 3.3, Java 21 – architecture hexagonale
  domain/model               CentreDeCout, Budget, RegleRefacturation, QuotePart (Java pur)
  domain/service             MoteurRepartition (plus fort reste), Hierarchie
  application                ServiceReferentiel
  adapter/in/web             API REST, validation Jakarta, erreurs RFC 7807
  adapter/out/persistence    JPA (Jakarta EE), Flyway, PostgreSQL
web/                         Angular 19, PrimeNG 19 (arbre, onglets, tableaux), PrimeFlex
```

ArchUnit vérifie l'indépendance du domaine. PostgreSQL double les invariants (format des codes, mois valide, seuil, quotes-parts positives, unicité budget par centre et par mois).

## Démarrage rapide

```bash
cp .env.example .env        # puis changer le mot de passe
docker compose up -d --build
```

- Interface : http://localhost:4200
- API et OpenAPI : http://localhost:8080/swagger-ui.html

## API

| Méthode | Chemin | Rôle |
|---|---|---|
| POST / GET | `/api/centres` | créer, lister les centres |
| PUT | `/api/budgets` | créer ou mettre à jour le budget d'un centre pour un mois |
| GET | `/api/budgets?mois=2027-03` | budgets du mois |
| GET | `/api/budgets/{centre}/{mois}/etat?consomme=8500` | taux de consommation et niveau d'alerte |
| PUT / GET | `/api/regles` | enregistrer, lister les règles |
| POST | `/api/regles/{ressource}/simulation` | répartir un coût (`{"cout": 12345.67}`) |

## Tests

| Niveau | Outils | Commande |
|---|---|---|
| Domaine | JUnit 5, AssertJ, tests paramétrés aux bornes, test de propriété (200 tirages) | `cd chargeback-api && mvn test` |
| Application, web, architecture | adaptateur en mémoire, MockMvc, ArchUnit | `mvn test` |
| Intégration | Testcontainers PostgreSQL 16, Flyway | `mvn verify` (Docker requis) |
| Front-end | Jasmine, Karma | `cd web && npm run test:ci` |
| Bout en bout | Playwright sur Docker Compose | `docker compose up -d` puis `cd web && npm run e2e` |

## Feuille de route

| Lot | Contenu | État |
|---|---|---|
| 1 | Référentiel, budgets, règles, simulation de répartition | livré |
| 2 | Service `billing-ingest` (FastAPI) : imports AWS CUR, Azure Cost Management, GCP BigQuery | à faire |
| 3 | Normalisation FOCUS (PySpark), allocation Scala, Hive, Data Vault, marts, Impala | à faire |
| 4 | dbt, Elementary, Airflow, Databricks | à faire |
| 5 | Collecte des pipelines Jenkins/GitHub Actions (MongoDB), score de risque | à faire |
| 6 | Prévisions MLflow, alertes Grafana, AWS Budgets (CloudFormation) | à faire |
| 7 | Agent « explique ma facture » (Spring AI + pgvector), Power BI | à faire |
| 8 | Terraform, Ansible, Puppet, XL Deploy, durcissement, version 1.0.0 | à faire |

## Limites connues

- Pas d'authentification au lot 1 ; la consommation est saisie manuellement jusqu'au lot 2.
- Fortify et XL Deploy (lots suivants) sont sous licence : intégration préparée ou version d'évaluation, ce sera précisé ici.
