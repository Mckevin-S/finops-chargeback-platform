terraform {
  required_version = ">= 1.6"
  required_providers {
    aws     = { source = "hashicorp/aws", version = "~> 5.80" }
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.14" }
    google  = { source = "hashicorp/google", version = "~> 6.14" }
  }
  # État distant à configurer par environnement (S3 + verrou DynamoDB), jamais commité.
  backend "s3" {}
}

provider "aws" {
  region = var.region_aws
  default_tags {
    tags = { projet = var.projet, centre_cout = var.centre_cout, gere_par = "terraform" }
  }
}

provider "azurerm" {
  features {}
  subscription_id = var.azure_subscription_id
}

provider "google" {
  project = var.gcp_projet
  region  = var.region_gcp
}
