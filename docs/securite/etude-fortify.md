# Étude comparative des outils d'analyse statique (SAST)

Objectif : choisir l'outil SAST de la chaîne pour un contexte bancaire (Java/Spring, TypeScript/Angular, Python).

| Critère | Fortify SCA (OpenText) | Checkmarx One (SAST) | Semgrep | SonarQube |
|---|---|---|---|---|
| Licence | commerciale | commerciale | moteur open source, règles Pro payantes | Community gratuite, éditions payantes |
| Profondeur d'analyse | flux de données inter-procédural poussé | flux de données inter-procédural poussé | motifs + flux intra-fichier (Pro : inter-fichiers) | qualité + sécurité, taint analysis en éditions payantes |
| Langages du projet | Java, TS, Python | Java, TS, Python | Java, TS, Python | Java, TS, Python |
| Intégration CI | plugins Jenkins/Azure DevOps, ScanCentral | plugin Jenkins, GitHub Action | conteneur, GitHub Action, SARIF | scanner Maven/npm, Quality Gate |
| Faux positifs | moyens, revue nécessaire (Audit Workbench) | moyens | faibles avec règles adaptées | faibles |
| Exigences réglementaires | rapports PCI-DSS, OWASP, CWE prêts à l'emploi | idem | à construire | partiels |
| Coût indicatif | élevé (licences par application/développeur) | élevé | faible à moyen | faible à moyen |

## Recommandation

- **Projet de démonstration** : Semgrep (bloquant en CI) + SonarQube (qualité, dette technique) – sans licence.
- **DSI bancaire** : Fortify ou Checkmarx en analyse de fond (nuit, avant mise en production) pour la profondeur et les rapports
  d'audit, Semgrep conservé sur chaque commit pour la rapidité.

## Intégration prévue de Fortify (si licence disponible)

```bash
sourceanalyzer -b finops -clean
sourceanalyzer -b finops mvn -f chargeback-api/pom.xml package -DskipTests
sourceanalyzer -b finops -scan -f finops.fpr
FPRUtility -information -search -query "[fortify priority order]:critical" -project finops.fpr
```

Ce script n'est pas exécuté en CI : la licence Fortify n'est pas disponible pour ce projet. Le coût des licences SAST
est suivi comme ressource partagée (étiquette PARTAGE) et réparti entre les centres de coût par la plateforme.
