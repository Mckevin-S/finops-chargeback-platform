import { TreeNode } from 'primeng/api';

export interface CentreDeCout { code: string; libelle: string; metier: string; codeParent: string | null; }
export interface Budget { codeCentre: string; mois: string; montant: number; seuilAlertePourcent: number; }
export interface QuotePart { codeCentre: string; pourcentage: number; }
export interface RegleRefacturation { codeRessource: string; description: string | null; quotesParts: QuotePart[]; }
export type NiveauAlerte = 'NORMAL' | 'ALERTE' | 'DEPASSEMENT';
export interface EtatBudget { budget: Budget; consomme: number; tauxConsommation: number; niveau: NiveauAlerte; }
export interface ResultatImport { fournisseur: string; lignes_lues: number; lignes_nouvelles: number; total_eur: string; non_attribue_eur: string; }

export function severiteNiveau(n: NiveauAlerte): 'success' | 'warn' | 'danger' {
  return n === 'NORMAL' ? 'success' : n === 'ALERTE' ? 'warn' : 'danger';
}

export interface Allocation { codeCentre: string; pourcentage: number; montant: number; }

/** Construit l'arbre PrimeNG à partir de la liste plate des centres (parents avant ou après les enfants). */
export function versArbre(centres: CentreDeCout[]): TreeNode<CentreDeCout>[] {
  const noeuds = new Map<string, TreeNode<CentreDeCout>>();
  centres.forEach(c => noeuds.set(c.code, { key: c.code, label: `${c.code} – ${c.libelle}`, data: c, children: [], expanded: true }));
  const racines: TreeNode<CentreDeCout>[] = [];
  centres.forEach(c => {
    const noeud = noeuds.get(c.code)!;
    const parent = c.codeParent ? noeuds.get(c.codeParent) : undefined;
    if (parent) {
      parent.children!.push(noeud);
    } else {
      racines.push(noeud);
    }
  });
  return racines;
}

/** Somme des quotes-parts, arrondie à 0,01 pour éviter les erreurs de flottants. */
export function totalQuotesParts(parts: QuotePart[]): number {
  return Math.round(parts.reduce((s, p) => s + (Number(p.pourcentage) || 0), 0) * 100) / 100;
}
