# ADR 0003 – Coût et risque des pipelines CI/CD

**Statut** : accepté

## Contexte
L'usine logicielle (runners, licences SAST) est un coût mutualisé et un risque de sécurité.

## Décision
Webhooks GitHub signés (HMAC SHA-256) et builds Jenkins stockés dans MongoDB (idempotents) ; coût à la minute entamée selon le tarif du runner ; score de risque calculé à partir des SARIF (un secret exposé vaut 50 points).

## Conséquences
Le coût d'une chaîne et son niveau de risque sont visibles ensemble ; les tarifs sont paramétrables.
