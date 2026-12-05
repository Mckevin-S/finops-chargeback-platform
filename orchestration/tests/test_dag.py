"""Intégrité du DAG : import sans erreur, tâches et dépendances attendues (exécuté en CI avec Airflow)."""
import pytest

airflow = pytest.importorskip("airflow")


def test_dag_valide():
    from airflow.models import DagBag

    bag = DagBag(dag_folder="dags", include_examples=False)
    assert bag.import_errors == {}
    dag = bag.get_dag("finops_quotidien")
    assert {t.task_id for t in dag.tasks} == {"focus_pyspark", "allocation_scala", "dbt_build",
                                              "rapport_elementary", "publication_bigquery"}
    assert dag.get_task("dbt_build").downstream_task_ids == {"rapport_elementary", "publication_bigquery"}
    assert dag.catchup is False
