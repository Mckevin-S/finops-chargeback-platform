variable "projet" {
  type    = string
  default = "finops-chargeback-platform"
}

variable "centre_cout" {
  type    = string
  default = "DSI-FINOPS"
}

variable "environnement" {
  type = string
  validation {
    condition     = contains(["dev", "recette", "prod"], var.environnement)
    error_message = "environnement : dev, recette ou prod."
  }
}

variable "region_aws" {
  type    = string
  default = "eu-west-3"
}

variable "azure_subscription_id" {
  type      = string
  sensitive = true
}

variable "azure_localisation" {
  type    = string
  default = "francecentral"
}

variable "gcp_projet" {
  type = string
}

variable "region_gcp" {
  type    = string
  default = "europe-west9"
}

variable "images" {
  type    = list(string)
  default = ["chargeback-api", "web", "billing-ingest", "collecteurs", "agent"]
}
