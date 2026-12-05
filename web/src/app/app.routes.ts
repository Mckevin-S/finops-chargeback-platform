import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', pathMatch: 'full', redirectTo: 'referentiel' },
  { path: 'referentiel', loadComponent: () => import('./referentiel/referentiel-page.component').then(m => m.ReferentielPageComponent) },
  { path: 'agent', loadComponent: () => import('./agent/agent-page.component').then(m => m.AgentPageComponent) },
  { path: '**', redirectTo: 'referentiel' },
];
