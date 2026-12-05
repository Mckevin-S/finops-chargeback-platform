import { Locator, expect, test } from '@playwright/test';

async function saisir(champ: Locator, valeur: string): Promise<void> {
  await champ.click();
  await champ.press('Control+a');
  await champ.pressSequentially(valeur);
}

// Prépare le référentiel par l'API, puis vérifie la simulation dans l'interface.
test('la simulation répartit une facture au centime près', async ({ page, request }) => {
  const suffixe = Date.now().toString(36).toUpperCase();
  const racine = `GRP-${suffixe}`;
  for (const c of [
    { code: racine, libelle: 'Groupe', metier: 'Holding', codeParent: null },
    { code: `CRED-${suffixe}`, libelle: 'Crédit', metier: 'Banque de détail', codeParent: racine },
    { code: `MARC-${suffixe}`, libelle: 'Marchés', metier: 'BFI', codeParent: racine },
  ]) {
    expect((await request.post('/api/centres', { data: c })).ok()).toBeTruthy();
  }
  const ressource = `cluster-${suffixe.toLowerCase()}`;
  expect((await request.put('/api/regles', { data: {
    codeRessource: ressource, description: 'Cluster partagé',
    quotesParts: [{ codeCentre: `CRED-${suffixe}`, pourcentage: 33.33 }, { codeCentre: `MARC-${suffixe}`, pourcentage: 66.67 }],
  } })).ok()).toBeTruthy();

  await page.goto('/referentiel');
  await expect(page.getByText(`${racine} – Groupe`)).toBeVisible();
  await page.getByRole('tab', { name: 'Règles de refacturation' }).click();
  await page.getByLabel('Ressource à simuler').click();
  await page.getByRole('option', { name: ressource }).click();
  await saisir(page.getByLabel('Coût facturé'), '100');
  await page.getByRole('button', { name: 'Répartir' }).click();
  await expect(page.getByRole('row').filter({ hasText: 'Total refacturé' })).toContainText('100,00');
});
