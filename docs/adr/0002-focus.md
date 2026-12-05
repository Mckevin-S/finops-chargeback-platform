# ADR 0002 – Format pivot FinOps FOCUS

**Statut** : accepté

## Contexte
AWS, Azure et GCP publient des exports aux colonnes, devises et étiquettes différentes.

## Décision
Normalisation vers un sous-ensemble de FOCUS 1.1 (fournisseur, compte, service, ressource, région, date, coût, devise) plus l'étiquette centre_cout ; conversion en euros au taux du jour ; une devise sans taux bloque l'import.

## Conséquences
Un seul modèle en aval (API, PySpark, dbt) ; ajout d'un fournisseur = un lecteur de plus.
