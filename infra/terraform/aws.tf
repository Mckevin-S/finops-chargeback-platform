# Data Lake : chiffré par clé KMS dédiée, versionné, aucun accès public, journalisation des accès.
data "aws_caller_identity" "courant" {}

resource "aws_kms_key" "lake" {
  description         = "Chiffrement du data lake ${var.projet}"
  enable_key_rotation = true
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "Administration"
      Effect    = "Allow"
      Principal = { AWS = "arn:aws:iam::${data.aws_caller_identity.courant.account_id}:root" }
      Action    = "kms:*"
      Resource  = "*"
    }]
  })
}

resource "aws_s3_bucket" "lake" {
  #checkov:skip=CKV2_AWS_62:pas de traitement événementiel sur le lake (chargements planifiés par Airflow)
  #checkov:skip=CKV_AWS_144:la résilience est assurée par la copie Azure (azure.tf), pas par une réplication S3
  bucket = "${var.projet}-lake-${var.environnement}"
}

resource "aws_s3_bucket_versioning" "lake" {
  bucket = aws_s3_bucket.lake.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "lake" {
  bucket = aws_s3_bucket.lake.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.lake.arn
    }
    bucket_key_enabled = true
  }
}

resource "aws_s3_bucket_public_access_block" "lake" {
  bucket                  = aws_s3_bucket.lake.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket" "journaux" { # NOSONAR(terraform:S6258) compartiment cible des journaux d'accès : il ne se journalise pas lui-même
  #checkov:skip=CKV2_AWS_62:journaux d'accès, aucun traitement événementiel
  #checkov:skip=CKV_AWS_144:journaux conservés dans la région, pas de réplication
  #checkov:skip=CKV_AWS_18:ce compartiment reçoit lui-même les journaux d'accès
  bucket = "${var.projet}-journaux-${var.environnement}"
}

resource "aws_s3_bucket_versioning" "journaux" {
  bucket = aws_s3_bucket.journaux.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "journaux" {
  bucket = aws_s3_bucket.journaux.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.lake.arn
    }
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "journaux" {
  bucket = aws_s3_bucket.journaux.id
  rule {
    id     = "retention-journaux"
    status = "Enabled"
    filter {}
    expiration {
      days = 400
    }
    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}

resource "aws_s3_bucket_public_access_block" "journaux" {
  bucket                  = aws_s3_bucket.journaux.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_logging" "lake" {
  bucket        = aws_s3_bucket.lake.id
  target_bucket = aws_s3_bucket.journaux.id
  target_prefix = "lake/"
}

resource "aws_s3_bucket_lifecycle_configuration" "lake" {
  bucket = aws_s3_bucket.lake.id
  rule {
    id     = "zone-brute-froide"
    status = "Enabled"
    filter {
      prefix = "brut/"
    }
    transition {
      days          = 90
      storage_class = "GLACIER_IR"
    }
    noncurrent_version_expiration {
      noncurrent_days = 365
    }
    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
  rule {
    id     = "envois-incomplets"
    status = "Enabled"
    filter {}
    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}

# Registres d'images : analyse à l'envoi, étiquettes immuables, chiffrement KMS.
resource "aws_ecr_repository" "images" {
  for_each             = toset(var.images)
  name                 = "${var.projet}/${each.key}"
  image_tag_mutability = "IMMUTABLE"
  image_scanning_configuration {
    scan_on_push = true
  }
  encryption_configuration {
    encryption_type = "KMS"
    kms_key         = aws_kms_key.lake.arn
  }
}

# Accès HTTPS uniquement ; le compartiment des journaux autorise en plus le service de journalisation S3.
resource "aws_s3_bucket_policy" "lake" {
  bucket = aws_s3_bucket.lake.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "HttpsUniquement"
      Effect    = "Deny"
      Principal = "*"
      Action    = "s3:*"
      Resource  = [aws_s3_bucket.lake.arn, "${aws_s3_bucket.lake.arn}/*"]
      Condition = { Bool = { "aws:SecureTransport" = "false" } }
    }]
  })
}

resource "aws_s3_bucket_policy" "journaux" {
  bucket = aws_s3_bucket.journaux.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "HttpsUniquement"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:*"
        Resource  = [aws_s3_bucket.journaux.arn, "${aws_s3_bucket.journaux.arn}/*"]
        Condition = { Bool = { "aws:SecureTransport" = "false" } }
      },
      {
        Sid       = "JournalisationS3"
        Effect    = "Allow"
        Principal = { Service = "logging.s3.amazonaws.com" }
        Action    = "s3:PutObject"
        Resource  = "${aws_s3_bucket.journaux.arn}/*"
        Condition = { StringEquals = { "aws:SourceAccount" = data.aws_caller_identity.courant.account_id } }
      }
    ]
  })
}
