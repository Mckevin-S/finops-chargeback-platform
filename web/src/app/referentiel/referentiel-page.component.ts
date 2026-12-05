import { Component, OnInit, inject, signal } from '@angular/core';
import { CurrencyPipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpErrorResponse } from '@angular/common/http';
import { TreeNode, MessageService } from 'primeng/api';
import { TreeModule } from 'primeng/tree';
import { TableModule } from 'primeng/table';
import { ButtonModule } from 'primeng/button';
import { InputTextModule } from 'primeng/inputtext';
import { InputNumberModule } from 'primeng/inputnumber';
import { SelectModule } from 'primeng/select';
import { TabsModule } from 'primeng/tabs';
import { TagModule } from 'primeng/tag';
import { ReferentielService } from './referentiel.service';
import {
  Allocation, Budget, CentreDeCout, EtatBudget, NiveauAlerte, QuotePart, RegleRefacturation, severiteNiveau,
  totalQuotesParts, versArbre,
} from './referentiel.model';

@Component({
  selector: 'app-referentiel-page',
  imports: [FormsModule, TreeModule, TableModule, ButtonModule, InputTextModule, InputNumberModule, SelectModule,
    TabsModule, TagModule, CurrencyPipe],
  templateUrl: './referentiel-page.component.html',
})
export class ReferentielPageComponent implements OnInit {
  private readonly service = inject(ReferentielService);
  private readonly messages = inject(MessageService);

  readonly centres = signal<CentreDeCout[]>([]);
  readonly arbre = signal<TreeNode<CentreDeCout>[]>([]);
  readonly budgets = signal<Budget[]>([]);
  readonly regles = signal<RegleRefacturation[]>([]);
  readonly allocations = signal<Allocation[]>([]);
  readonly etats = signal<EtatBudget[]>([]);
  fournisseur: 'aws' | 'azure' | 'gcp' = 'aws';
  readonly fournisseurs = [{ label: 'AWS (CUR)', value: 'aws' }, { label: 'Azure', value: 'azure' }, { label: 'GCP (BigQuery)', value: 'gcp' }];

  nouveauCentre: CentreDeCout = { code: '', libelle: '', metier: '', codeParent: null };
  mois = new Date().toISOString().slice(0, 7);
  nouveauBudget: Budget = { codeCentre: '', mois: this.mois, montant: 0, seuilAlertePourcent: 80 };
  nouvelleRegle: RegleRefacturation = { codeRessource: '', description: '', quotesParts: [this.part(), this.part()] };
  simulation = { codeRessource: '', cout: 0 };

  ngOnInit(): void {
    this.chargerCentres();
    this.chargerBudgets();
    this.chargerRegles();
  }

  get total(): number {
    return totalQuotesParts(this.nouvelleRegle.quotesParts);
  }

  chargerCentres(): void {
    this.service.centres().subscribe({
      next: c => { this.centres.set(c); this.arbre.set(versArbre(c)); },
      error: e => this.erreur(e),
    });
  }

  chargerBudgets(): void {
    this.service.budgets(this.mois).subscribe({ next: b => this.budgets.set(b), error: e => this.erreur(e) });
    this.service.etats(this.mois).subscribe({ next: e => this.etats.set(e), error: e => this.erreur(e) });
  }

  importer(evt: Event): void {
    const fichier = (evt.target as HTMLInputElement).files?.[0];
    if (!fichier) return;
    this.service.importerFacture(this.fournisseur, fichier).subscribe({
      next: r => {
        this.messages.add({ severity: 'success', summary: 'Facture importée',
          detail: `${r.lignes_nouvelles} nouvelle(s) ligne(s) sur ${r.lignes_lues}, ${r.total_eur} € dont ${r.non_attribue_eur} € non attribués` });
        this.chargerBudgets();
      },
      error: e => this.erreur(e),
    });
  }

  severiteNiveau(n: NiveauAlerte) {
    return severiteNiveau(n);
  }

  chargerRegles(): void {
    this.service.regles().subscribe({ next: r => this.regles.set(r), error: e => this.erreur(e) });
  }

  creerCentre(): void {
    this.service.creerCentre(this.nouveauCentre).subscribe({
      next: c => {
        this.succes(`Centre ${c.code} créé`);
        this.nouveauCentre = { code: '', libelle: '', metier: '', codeParent: null };
        this.chargerCentres();
      },
      error: e => this.erreur(e),
    });
  }

  definirBudget(): void {
    this.service.definirBudget({ ...this.nouveauBudget, mois: this.mois }).subscribe({
      next: () => { this.succes('Budget enregistré'); this.chargerBudgets(); },
      error: e => this.erreur(e),
    });
  }

  ajouterPart(): void {
    this.nouvelleRegle.quotesParts.push(this.part());
  }

  retirerPart(i: number): void {
    this.nouvelleRegle.quotesParts.splice(i, 1);
  }

  enregistrerRegle(): void {
    if (this.total !== 100) {
      this.messages.add({ severity: 'warn', summary: 'Règle incomplète', detail: `La somme fait ${this.total} %, elle doit faire 100 %` });
      return;
    }
    this.service.enregistrerRegle(this.nouvelleRegle).subscribe({
      next: r => { this.succes(`Règle ${r.codeRessource} enregistrée`); this.chargerRegles(); },
      error: e => this.erreur(e),
    });
  }

  simuler(): void {
    this.service.simuler(this.simulation.codeRessource, this.simulation.cout).subscribe({
      next: a => this.allocations.set(a),
      error: e => this.erreur(e),
    });
  }

  totalAlloue(): number {
    return Math.round(this.allocations().reduce((s, a) => s + a.montant, 0) * 100) / 100;
  }

  private part(): QuotePart {
    return { codeCentre: '', pourcentage: 0 };
  }

  private succes(detail: string): void {
    this.messages.add({ severity: 'success', summary: 'Enregistré', detail });
  }

  private erreur(e: HttpErrorResponse): void {
    this.messages.add({ severity: 'error', summary: 'Erreur', detail: (e.error && e.error.detail) || 'Service indisponible' });
  }
}
