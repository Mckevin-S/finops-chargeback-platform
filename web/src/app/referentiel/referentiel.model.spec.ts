import { totalQuotesParts, versArbre } from './referentiel.model';

describe('Modèle du référentiel', () => {
  it('construit l’arbre quel que soit l’ordre des centres', () => {
    const arbre = versArbre([
      { code: 'CREDIT', libelle: 'Crédit', metier: 'BDD', codeParent: 'GROUPE' },
      { code: 'GROUPE', libelle: 'Groupe', metier: 'Holding', codeParent: null },
      { code: 'MARCHES', libelle: 'Marchés', metier: 'BFI', codeParent: 'GROUPE' },
    ]);
    expect(arbre.length).toBe(1);
    expect(arbre[0].key).toBe('GROUPE');
    expect(arbre[0].children!.map(n => n.key)).toEqual(['CREDIT', 'MARCHES']);
  });

  it('additionne les quotes-parts sans erreur de flottant', () => {
    expect(totalQuotesParts([
      { codeCentre: 'A', pourcentage: 33.33 }, { codeCentre: 'B', pourcentage: 33.33 }, { codeCentre: 'C', pourcentage: 33.34 },
    ])).toBe(100);
    expect(totalQuotesParts([{ codeCentre: 'A', pourcentage: 0.1 }, { codeCentre: 'B', pourcentage: 0.2 }])).toBe(0.3);
  });
});
