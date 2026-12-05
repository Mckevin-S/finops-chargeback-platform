import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { ButtonModule } from 'primeng/button';
import { InputTextModule } from 'primeng/inputtext';
import { CardModule } from 'primeng/card';
import { MessageService } from 'primeng/api';

export interface ReponseAgent { reponse: string; sources: string[]; mode: string; }

@Component({
  selector: 'app-agent-page',
  imports: [FormsModule, ButtonModule, InputTextModule, CardModule],
  template: `
    <h2 class="mt-0">Explique ma facture</h2>
    <div class="flex flex-wrap gap-2 align-items-end mb-3">
      <span class="flex flex-column gap-1"><label for="centre">Centre de coût</label>
        <input pInputText id="centre" [(ngModel)]="centre" /></span>
      <span class="flex flex-column gap-1"><label for="mois-agent">Mois</label>
        <input pInputText id="mois-agent" type="month" [(ngModel)]="mois" /></span>
      <p-button label="Expliquer" icon="pi pi-search" (onClick)="expliquer()" [disabled]="!centre || !mois" />
    </div>
    <div class="flex gap-2 align-items-end mb-3">
      <span class="flex flex-column gap-1 flex-1" style="max-width: 40rem"><label for="question-agent">Question sur les règles FinOps</label>
        <input pInputText id="question-agent" [(ngModel)]="question" /></span>
      <p-button label="Demander" icon="pi pi-send" [outlined]="true" (onClick)="demander()" [disabled]="question.trim().length < 3" />
    </div>
    @if (reponse(); as r) {
      <p-card>
        <p class="white-space-pre-line mt-0" data-testid="reponse">{{ r.reponse }}</p>
        <small>Sources : {{ r.sources.join(' ; ') }}</small>
      </p-card>
    }
  `,
})
export class AgentPageComponent {
  private readonly http = inject(HttpClient);
  private readonly messages = inject(MessageService);
  centre = '';
  mois = new Date().toISOString().slice(0, 7);
  question = '';
  readonly reponse = signal<ReponseAgent | null>(null);

  expliquer(): void {
    this.envoyer('/agent/explications', { centre_cout: this.centre, mois: this.mois });
  }

  demander(): void {
    this.envoyer('/agent/questions', { question: this.question });
  }

  private envoyer(url: string, corps: object): void {
    this.http.post<ReponseAgent>(url, corps).subscribe({
      next: r => this.reponse.set(r),
      error: (e: HttpErrorResponse) => this.messages.add({ severity: 'error', summary: 'Agent indisponible', detail: e.message }),
    });
  }
}
