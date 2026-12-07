# finops-chargeback-platform

Plateforme FinOps de refacturation interne des coûts cloud et de l'usine logicielle aux métiers d'une DSI bancaire : import des factures AWS, Azure et GCP, normalisation FOCUS, répartition des ressources partagées au centime près, budgets et alertes, prévision de fin de mois, explication des écarts, coût et risque de chaque pipeline CI/CD.

Toutes les factures et exécutions sont **simulées** : aucun identifiant cloud ni donnée réelle.

## Fonctionnalités

| Domaine | Ce que fait la plateforme | Où |
|---|---|---|
| Référentiel | centres de coût en arbre (5 niveaux, sans cycle), budgets mensuels avec seuil d'alerte, clés de répartition à 100 %, simulation au centime près (plus fort reste) | `chargeback-api/`, `web/` |
| Factures | import AWS CUR, Azure Cost Management, export BigQuery GCP ; normalisation FOCUS ; conversion en euros (cache SQLite des taux) ; import idempotent | `billing-ingest/` |
| Budgets | consommation réelle lue dans les factures, niveaux NORMAL / ALERTE / DÉPASSEMENT, prévision de fin de mois (régression, rétro-test suivi dans MLflow) | `chargeback-api/`, `billing-ingest/` |
| Pipelines | collecte des exécutions GitHub Actions (webhook signé HMAC) et Jenkins dans MongoDB, coût à la minute, score de risque à partir des SARIF | `collecteurs/` |
| Données | FOCUS en PySpark, Data Vault des ressources, marts ; allocation des coûts partagés en Spark Scala ; tables Hive, contrôles Impala | `pipelines/` |
| Transformation | refacturation par centre, KPI (part non attribuée, part mutualisée), clés en seed, tests de complétude, Elementary | `dbt/` |
| Orchestration | DAG Airflow quotidien, Asset Bundle Databricks, publication BigQuery | `orchestration/`, `databricks/` |
| Restitution | Prometheus + Grafana, kit Power BI | `supervision/`, `powerbi/` |
| Agent | « explique ma facture » (écarts par service commentés) et réponses sourcées sur les règles FinOps (RAG, pgvector) | `agent/` |
| DevSecOps | gitleaks, Semgrep, KICS, Snyk, OWASP ZAP, Jenkinsfile, cartographie des risques, étude Fortify | `.github/`, `infra/jenkins/`, `docs/securite/` |
| Infrastructure | Terraform (AWS, Azure, GCP), CloudFormation (AWS Budgets, alertes SNS chiffrées), Ansible, Puppet, XL Deploy | `infra/` |

## Architecture

```
web (Angular 19, PrimeNG) ──nginx──► chargeback-api (Spring Boot 3.3, hexagonal) ──► PostgreSQL 16
      │                                   └──► billing-ingest (FastAPI : factures, prévisions, écarts)
      ├──► /billing → billing-ingest           collecteurs (FastAPI, MongoDB) ◄── webhooks GitHub, Jenkins
      └──► /agent   → agent (FastAPI, pgvector) ──► billing-ingest
pipelines/ (PySpark, Spark Scala, Hive, Impala) ──► dbt ──► BigQuery, Power BI   (Airflow ou Databricks Jobs)
```

Décisions d'architecture : `docs/adr/`.

## Démarrage rapide

```bash
cp .env.example .env
docker compose up -d --build
docker compose --profile supervision up -d   # Prometheus et Grafana
```

Interface : http://localhost:4200 (Référentiel, Explique ma facture). Les factures de démonstration se trouvent dans `billing-ingest/tests/exemples/`.

## Tests

| Composant | Commande |
|---|---|
| API Java | `cd chargeback-api && mvn verify` (domaine, propriété sur 200 tirages, MockMvc, ArchUnit, Testcontainers, adaptateur HTTP) |
| Services Python | `pip install -r requirements-dev.txt && pytest` dans `billing-ingest/`, `collecteurs/`, `agent/` |
| Pipelines | `cd pipelines && pytest` ; `cd pipelines/scala && sbt test` |
| dbt | `cd dbt && dbt build --target local --exclude package:elementary` (DuckDB) ; en CI : PostgreSQL + Elementary (`charger_postgres.py`) |
| Front-end et bout en bout | `cd web && npm run test:ci` ; `npm run e2e` sur l'application démarrée |

## Limites connues (honnêtes)

- **Cloudera CDP** : remplacé par une pile HDFS/Hive/Impala locale (`pipelines/docker-compose.data.yml`), non exécutée en CI.
- **Fortify**, **XL Deploy** : sous licence ; étude et manifeste fournis, non exécutés.
- **Databricks**, **BigQuery**, **AWS Budgets** : configurations validées mais non déployées (pas de compte cloud lié au dépôt).
- **Elementary** ne prend pas en charge DuckDB : il tourne en CI sur PostgreSQL, où les marts sont chargés par `dbt/charger_postgres.py`.
- **Power BI** : `.pbix` non versionné ; `powerbi/` permet de le construire.
- **Agent** : réalisé en Python plutôt qu'avec Spring AI ; sans clé d'API, l'explication est calculée et les réponses sont des extraits cités.
- Pas d'authentification des utilisateurs : prochaine étape.
