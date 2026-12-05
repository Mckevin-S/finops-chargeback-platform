import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { ReferentielService } from './referentiel.service';

describe('ReferentielService', () => {
  let service: ReferentielService;
  let http: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    service = TestBed.inject(ReferentielService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('demande les budgets du mois', () => {
    service.budgets('2027-03').subscribe();
    http.expectOne(r => r.url === '/api/budgets' && r.params.get('mois') === '2027-03').flush([]);
  });

  it('simule sur la ressource encodée', () => {
    service.simuler('cluster k8s', 10).subscribe();
    const req = http.expectOne('/api/regles/cluster%20k8s/simulation');
    expect(req.request.body).toEqual({ cout: 10 });
    req.flush([]);
  });
});
