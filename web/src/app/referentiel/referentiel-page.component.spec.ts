import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of } from 'rxjs';
import { MessageService } from 'primeng/api';
import { providePrimeNG } from 'primeng/config';
import { ReferentielPageComponent } from './referentiel-page.component';
import { ReferentielService } from './referentiel.service';

describe('ReferentielPageComponent', () => {
  let fixture: ComponentFixture<ReferentielPageComponent>;
  let service: jasmine.SpyObj<ReferentielService>;
  let messages: MessageService;

  beforeEach(async () => {
    service = jasmine.createSpyObj<ReferentielService>('ReferentielService',
      ['centres', 'creerCentre', 'budgets', 'definirBudget', 'regles', 'enregistrerRegle', 'simuler', 'etats', 'importerFacture']);
    service.centres.and.returnValue(of([{ code: 'GROUPE', libelle: 'Groupe', metier: 'Holding', codeParent: null }]));
    service.budgets.and.returnValue(of([]));
    service.regles.and.returnValue(of([]));
    service.etats.and.returnValue(of([{ budget: { codeCentre: 'CREDIT', mois: '2027-03', montant: 10000, seuilAlertePourcent: 80 },
      consomme: 10500, tauxConsommation: 105, niveau: 'DEPASSEMENT' }]));
    await TestBed.configureTestingModule({
      imports: [ReferentielPageComponent],
      providers: [provideNoopAnimations(), providePrimeNG(), MessageService, { provide: ReferentielService, useValue: service }],
    }).compileComponents();
    fixture = TestBed.createComponent(ReferentielPageComponent);
    messages = TestBed.inject(MessageService);
    fixture.detectChanges();
  });

  it('charge et affiche l’arbre des centres', () => {
    expect(fixture.componentInstance.arbre()[0].label).toBe('GROUPE – Groupe');
  });

  it('refuse d’envoyer une règle dont la somme ne fait pas 100 %', () => {
    const spy = spyOn(messages, 'add');
    const c = fixture.componentInstance;
    c.nouvelleRegle = { codeRessource: 'cluster', description: '', quotesParts: [
      { codeCentre: 'A', pourcentage: 60 }, { codeCentre: 'B', pourcentage: 30 }] };
    c.enregistrerRegle();
    expect(service.enregistrerRegle).not.toHaveBeenCalled();
    expect(spy).toHaveBeenCalledWith(jasmine.objectContaining({ severity: 'warn' }));
  });

  it('charge l’état des budgets avec leur niveau d’alerte', () => {
    expect(fixture.componentInstance.etats()[0].niveau).toBe('DEPASSEMENT');
  });

  it('importe une facture et recharge les budgets', () => {
    service.importerFacture.and.returnValue(of({ fournisseur: 'aws', lignes_lues: 3, lignes_nouvelles: 3, total_eur: '120.06', non_attribue_eur: '18.86' }));
    const fichier = new File(['x'], 'cur.csv');
    fixture.componentInstance.importer({ target: { files: [fichier] } } as unknown as Event);
    expect(service.importerFacture).toHaveBeenCalledWith('aws', fichier);
    expect(service.etats).toHaveBeenCalledTimes(2);
  });

  it('affiche le total refacturé de la simulation', () => {
    service.simuler.and.returnValue(of([
      { codeCentre: 'A', pourcentage: 33.33, montant: 33.33 },
      { codeCentre: 'B', pourcentage: 66.67, montant: 66.67 }]));
    const c = fixture.componentInstance;
    c.simulation = { codeRessource: 'cluster', cout: 100 };
    c.simuler();
    expect(c.totalAlloue()).toBe(100);
  });
});
