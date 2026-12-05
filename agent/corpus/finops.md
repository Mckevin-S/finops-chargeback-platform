# Règles FinOps de la DSI (version de démonstration)

## Étiquetage obligatoire
Toute ressource cloud porte l'étiquette centre_cout. Une ressource sans étiquette est comptée en NON-ATTRIBUE : son coût n'est refacturé à personne et doit être corrigé par l'équipe propriétaire avant la clôture du mois.

## Ressources partagées
Les ressources mutualisées (cluster Kubernetes de production, licences d'outils de sécurité, réseau) portent l'étiquette PARTAGE. Leur coût est réparti entre les centres selon une clé de répartition dont la somme fait 100 %, au centime près par la méthode du plus fort reste.

## Budgets et alertes
Chaque centre dispose d'un budget mensuel et d'un seuil d'alerte entre 50 et 100 %. Le niveau passe en alerte à partir du seuil et en dépassement au-delà de 100 %. Une prévision de fin de mois, fondée sur la tendance du coût cumulé, signale un dépassement probable avant qu'il ne survienne.

## Conversion des devises
Les factures en dollars ou en livres sont converties en euros avec le taux du jour de consommation, ou à défaut le dernier taux connu. Une devise sans taux bloque l'import : aucun coût n'est perdu silencieusement.

## Coût des pipelines
Chaque exécution de pipeline CI/CD est facturée à la minute entamée selon le tarif du runner. Le score de risque d'une chaîne combine les alertes des analyses de sécurité ; un secret exposé suffit à atteindre la moitié du score maximal.
