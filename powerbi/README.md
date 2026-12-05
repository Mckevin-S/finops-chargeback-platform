# Rapport Power BI « Refacturation FinOps »

Le fichier `.pbix` (binaire, Power BI Desktop sous Windows) n'est pas produit par la CI ; ce dossier permet de le construire.

1. `dbt build` dans `dbt/`, puis `python powerbi/export_powerbi.py dbt/finops.duckdb`.
2. Power BI Desktop : *Obtenir les données → Texte/CSV* sur les trois fichiers de `powerbi/donnees/` (séparateur `;`).
3. Mesures DAX :

```DAX
Coût refacturé = SUM(fct_refacturation[cout_refacture])
Part non attribuée = AVERAGE(kpi_finops[part_non_attribuee])
Coût refacturé M-1 = CALCULATE([Coût refacturé], PREVIOUSMONTH('Calendrier'[Date]))
Évolution = DIVIDE([Coût refacturé] - [Coût refacturé M-1], [Coût refacturé M-1])
```

4. Pages : *Refacturation* (matrice centre × mois), *Qualité de l'étiquetage* (jauge de la part non attribuée, cible < 5 %),
   *Mutualisation* (clés de répartition et part mutualisée).

En production : connecteur Google BigQuery (jeu `finops`) ou Azure Databricks à la place des CSV.
