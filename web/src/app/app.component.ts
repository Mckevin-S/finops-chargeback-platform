import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { ToastModule } from 'primeng/toast';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, RouterLink, RouterLinkActive, ToastModule],
  template: `
    <header class="flex align-items-center gap-3 px-4 py-3 bandeau">
      <i class="pi pi-wallet text-2xl"></i>
      <div>
        <h1 class="m-0 text-xl">FinOps Chargeback</h1>
        <small>Refacturation interne des coûts cloud – DSI bancaire</small>
      </div>
      <nav class="ml-auto flex gap-3">
        <a routerLink="/referentiel" routerLinkActive="actif">Référentiel</a>
        <a routerLink="/agent" routerLinkActive="actif">Explique ma facture</a>
      </nav>
    </header>
    <main class="p-4"><router-outlet /></main>
    <p-toast />
  `,
  styles: [`.bandeau { background: #1f4e79; color: #fff; } nav a { color: #fff; text-decoration: none; } nav a.actif { text-decoration: underline; }`],
})
export class AppComponent {}
