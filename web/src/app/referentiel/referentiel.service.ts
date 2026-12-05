import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { Allocation, Budget, CentreDeCout, EtatBudget, RegleRefacturation, ResultatImport } from './referentiel.model';

@Injectable({ providedIn: 'root' })
export class ReferentielService {
  private readonly http = inject(HttpClient);

  centres(): Observable<CentreDeCout[]> {
    return this.http.get<CentreDeCout[]>('/api/centres');
  }

  creerCentre(c: CentreDeCout): Observable<CentreDeCout> {
    return this.http.post<CentreDeCout>('/api/centres', c);
  }

  budgets(mois: string): Observable<Budget[]> {
    return this.http.get<Budget[]>('/api/budgets', { params: { mois } });
  }

  definirBudget(b: Budget): Observable<Budget> {
    return this.http.put<Budget>('/api/budgets', b);
  }

  etats(mois: string): Observable<EtatBudget[]> {
    return this.http.get<EtatBudget[]>('/api/budgets/etats', { params: { mois } });
  }

  importerFacture(fournisseur: 'aws' | 'azure' | 'gcp', fichier: File): Observable<ResultatImport> {
    const corps = new FormData();
    corps.append('fichier', fichier);
    return this.http.post<ResultatImport>(`/billing/imports/${fournisseur}`, corps);
  }

  regles(): Observable<RegleRefacturation[]> {
    return this.http.get<RegleRefacturation[]>('/api/regles');
  }

  enregistrerRegle(r: RegleRefacturation): Observable<RegleRefacturation> {
    return this.http.put<RegleRefacturation>('/api/regles', r);
  }

  simuler(codeRessource: string, cout: number): Observable<Allocation[]> {
    return this.http.post<Allocation[]>(`/api/regles/${encodeURIComponent(codeRessource)}/simulation`, { cout });
  }
}
