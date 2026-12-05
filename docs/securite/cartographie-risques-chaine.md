# Cartographie des risques de la chaîne de production applicative

Périmètre : du poste du développeur au déploiement en recette (GitHub Actions, Jenkins sur site, registres d'images, XL Deploy).

| # | Étape | Risque | Contrôle en place | Outil | Bloquant |
|---|---|---|---|---|---|
| R1 | Code source | Secret commité (mot de passe, clé cloud) | Analyse de tout l'historique à chaque push | gitleaks | oui |
| R2 | Code source | Vulnérabilité applicative (injection, désérialisation, XSS) | Analyse statique | Semgrep (règles `p/default`), SonarQube | oui (sévérité haute) |
| R3 | Dépendances | Bibliothèque vulnérable (Maven, npm, pip) | Analyse de composition | Snyk (si jeton configuré), Dependabot | oui (haute) |
| R4 | Infrastructure as code | Ressource exposée (bucket public, TLS faible, chiffrement absent) | Analyse IaC | KICS (Checkmarx), checkov en local | oui (haute) |
| R5 | Images | Image de base vulnérable, exécution en root | Images minimales, utilisateur non root, analyse ECR à l'envoi | Dockerfiles, ECR scan | non (alerte) |
| R6 | Chaîne CI | Action tierce compromise | Actions officielles épinglées en version majeure, permissions `contents: read` | GitHub Actions | — |
| R7 | Déploiement | Paquet modifié entre build et déploiement | Étiquettes d'image immuables, paquet `.dar` archivé par Jenkins | ECR, XL Deploy | — |
| R8 | Exécution | Faille exploitable sur l'application déployée | Analyse dynamique de référence | OWASP ZAP baseline | non (rapport) |
| R9 | Configuration | Serveur mal durci (SSH par mot de passe, pas de mises à jour) | Durcissement déclaratif | Ansible, Puppet | — |
| R10 | Données | Fuite de données de facturation | Exports simulés uniquement, aucun identifiant cloud dans le dépôt | générateurs `pipelines/` | — |
| R11 | Webhooks | Événement CI forgé envoyé au collecteur | Signature HMAC SHA-256 vérifiée à temps constant | `collecteurs` | oui |

## Chaîne cible (maquette)

1. **Commit** → gitleaks, Semgrep, tests unitaires (rapides, sur chaque branche).
2. **Pull request vers `develop`** → tests d'intégration (Testcontainers), KICS, Snyk, dbt, ZAP sur l'environnement Compose.
3. **Fusion sur `main`** → images construites une fois, étiquetées par version, envoyées au registre (analyse à l'envoi).
4. **Déploiement** → paquet XL Deploy référençant ces images immuables ; Ansible/Puppet garantissent l'état des serveurs.

## Limites connues

- Fortify et XL Deploy sont sous licence : voir `etude-fortify.md` et `infra/xldeploy/`.
- Les signatures d'images (Cosign) et la SBOM (Syft) sont la prochaine étape recommandée.
- Le score de risque de chaque pipeline (service `collecteurs`) est calculé à partir des SARIF de cette chaîne.
