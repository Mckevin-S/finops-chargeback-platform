output "bucket_lake" {
  value = aws_s3_bucket.lake.bucket
}

output "registres" {
  value = { for k, r in aws_ecr_repository.images : k => r.repository_url }
}

output "jeu_bigquery" {
  value = google_bigquery_dataset.marts.dataset_id
}
