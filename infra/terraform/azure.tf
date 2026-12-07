# Copie de sauvegarde du lake sur Azure (résilience multi-cloud) : TLS 1.2, aucun accès public, suppression réversible.
resource "azurerm_resource_group" "sauvegarde" {
  name     = "rg-${var.projet}-${var.environnement}"
  location = var.azure_localisation
}

resource "azurerm_storage_account" "sauvegarde" {
  #checkov:skip=CKV2_AZURE_33:accès réseau public désactivé ; point de terminaison privé à ajouter avec le réseau de production
  #checkov:skip=CKV2_AZURE_1:clé gérée par Microsoft acceptée pour une copie de sauvegarde de démonstration
  #checkov:skip=CKV_AZURE_33:aucun service de file d'attente utilisé
  #checkov:skip=CKV2_AZURE_21:journalisation des lectures à activer via Azure Monitor en production
  name                            = substr(replace("st${var.projet}${var.environnement}", "-", ""), 0, 24)
  resource_group_name             = azurerm_resource_group.sauvegarde.name
  location                        = azurerm_resource_group.sauvegarde.location
  account_tier                    = "Standard"
  account_replication_type        = "GRS"
  min_tls_version                 = "TLS1_2"
  https_traffic_only_enabled      = true
  allow_nested_items_to_be_public = false
  public_network_access_enabled   = false
  shared_access_key_enabled       = false

  identity {
    type = "SystemAssigned"
  }

  blob_properties {
    versioning_enabled = true
    delete_retention_policy {
      days = 30
    }
    container_delete_retention_policy {
      days = 30
    }
  }

  tags = { projet = var.projet, centre_cout = var.centre_cout }
}

resource "azurerm_storage_container" "lake" {
  #checkov:skip=CKV2_AZURE_21:journalisation des lectures à activer via Azure Monitor en production
  name                  = "lake"
  storage_account_id    = azurerm_storage_account.sauvegarde.id
  container_access_type = "private"
}
