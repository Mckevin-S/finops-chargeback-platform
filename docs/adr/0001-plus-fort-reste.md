# ADR 0001 – Répartition au centime par la méthode du plus fort reste

**Statut** : accepté

## Contexte
Un coût partagé réparti au prorata produit des fractions de centime ; un arrondi naïf crée des écarts entre facturé et refacturé.

## Décision
Chaque part est arrondie au centime inférieur, les centimes restants vont aux plus forts restes (puis à la plus grande quote-part, puis à l'ordre alphabétique). Même algorithme en Java (API) et en Spark Scala (batch), calcul en décimal.

## Conséquences
Total refacturé toujours égal au total facturé (test de propriété sur 200 tirages, test dbt de complétude).
