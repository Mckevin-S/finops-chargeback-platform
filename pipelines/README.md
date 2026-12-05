# Pipelines FinOps (lots 3 et 4)

| Étape | Code | Rôle |
|---|---|---|
| FOCUS | `src/finops/focus.py` | exports AWS CUR, Azure, GCP → colonnes FOCUS, conversion en euros (devise inconnue = échec) |
| Data Vault | `src/finops/vault.py` | hub et satellite des ressources (hashdiff) |
| Marts | `src/finops/marts.py` | coût par centre, par service, coûts partagés à répartir |
| Allocation | `scala/` (Spark Scala) | répartition des ressources partagées au centime près (plus fort reste) |
| Catalogue et contrôles | `hive/`, `impala/` | tables externes, rapprochements, part non attribuée |

```bash
pip install -r requirements.txt && pytest -q
LAKE_ROOT=lake python -m finops.pipeline
spark-submit --class finops.AllocationCouts scala/target/scala-2.12/allocation-couts_2.12-0.3.0.jar \
  lake/marts/couts_partages regles_exemple.csv lake/marts/cout_alloue
```

**Limite honnête** : comme pour credit-risk-lakehouse, la pile HDFS/Hive/Impala (`docker-compose.data.yml`) remplace
Cloudera CDP et n'est pas exécutée en CI ; les jobs PySpark et Scala, eux, sont testés.
