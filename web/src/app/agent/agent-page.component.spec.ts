import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { MessageService } from 'primeng/api';
import { providePrimeNG } from 'primeng/config';
import { AgentPageComponent } from './agent-page.component';

describe('AgentPageComponent', () => {
  it('demande l’explication d’un centre et affiche la réponse', async () => {
    await TestBed.configureTestingModule({
      imports: [AgentPageComponent],
      providers: [provideHttpClient(), provideHttpClientTesting(), provideNoopAnimations(), providePrimeNG(), MessageService],
    }).compileComponents();
    const f = TestBed.createComponent(AgentPageComponent);
    const http = TestBed.inject(HttpTestingController);
    f.componentInstance.centre = 'CREDIT';
    f.componentInstance.mois = '2027-04';
    f.componentInstance.expliquer();
    const req = http.expectOne('/agent/explications');
    expect(req.request.body).toEqual({ centre_cout: 'CREDIT', mois: '2027-04' });
    req.flush({ reponse: 'Le coût de CREDIT a augmenté de 490.40 €', sources: ['billing-ingest'], mode: 'calcul' });
    f.detectChanges();
    expect((f.nativeElement as HTMLElement).textContent).toContain('490.40');
    http.verify();
  });
});
