"""Chaîne FinOps quotidienne : exports cloud → FOCUS → allocation Scala → dbt (+ tests) → Elementary → BigQuery."""
from __future__ import annotations

import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

RACINE = os.environ.get("FINOPS_REPO", "/opt/finops-chargeback-platform")
LAKE = os.environ.get("LAKE_ROOT", f"{RACINE}/pipelines/lake")
ENV = {"LAKE_ROOT": LAKE, "PYTHONPATH": f"{RACINE}/pipelines/src", "DBT_PROFILES_DIR": f"{RACINE}/dbt"}

with DAG(
    dag_id="finops_quotidien",
    description="Normalisation des factures, répartition des coûts partagés, refacturation",
    start_date=datetime(2027, 3, 1),
    schedule="30 5 * * *",
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=10)},
    tags=["finops", "refacturation"],
) as dag:
    focus = BashOperator(task_id="focus_pyspark", bash_command="python -m finops.pipeline --date-chargement {{ ds }}",
                         env=ENV, append_env=True)
    allocation = BashOperator(
        task_id="allocation_scala",
        bash_command=(f"spark-submit --class finops.AllocationCouts "
                      f"{RACINE}/pipelines/scala/target/scala-2.12/allocation-couts_2.12-0.3.0.jar "
                      f"{LAKE}/marts/couts_partages {RACINE}/dbt/seeds/cle_repartition.csv {LAKE}/marts/cout_alloue"),
        env=ENV, append_env=True)
    dbt_build = BashOperator(task_id="dbt_build", bash_command=f'cd {RACINE}/dbt && dbt build --vars "lake_root: {LAKE}"',
                             env=ENV, append_env=True)
    elementary = BashOperator(task_id="rapport_elementary",
                              bash_command=f"cd {RACINE}/dbt && edr report --file-path {RACINE}/dbt/target/elementary.html",
                              env=ENV, append_env=True)
    bigquery = BashOperator(task_id="publication_bigquery", bash_command="python -m publication.bigquery --date-arrete {{ ds }}",
                            env={**ENV, "PYTHONPATH": f"{RACINE}/orchestration"}, append_env=True)

    focus >> allocation >> dbt_build >> [elementary, bigquery]
