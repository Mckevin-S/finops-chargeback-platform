# Jeu BigQuery des marts FinOps (lecture par Power BI), localisé en UE.
resource "google_bigquery_dataset" "marts" {
  #checkov:skip=CKV_GCP_81:données agrégées non nominatives ; chiffrement par défaut de Google accepté
  dataset_id                 = replace(var.projet, "-", "_")
  location                   = "EU"
  description                = "Marts publiés par le DAG quotidien"
  delete_contents_on_destroy = false
  labels                     = { projet = var.projet, centre_cout = lower(var.centre_cout) }
}
