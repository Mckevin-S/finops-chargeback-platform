package com.mckevin.finops.application;

import com.mckevin.finops.domain.model.Allocation;
import com.mckevin.finops.domain.model.Budget;
import com.mckevin.finops.domain.model.CentreDeCout;
import com.mckevin.finops.domain.model.QuotePart;
import com.mckevin.finops.domain.model.RegleMetierException;
import com.mckevin.finops.domain.model.RegleRefacturation;
import com.mckevin.finops.domain.model.RessourceIntrouvableException;
import com.mckevin.finops.domain.port.in.GererReferentielUseCase;
import com.mckevin.finops.domain.port.out.ReferentielRepository;
import com.mckevin.finops.domain.port.out.SourceConsommation;
import com.mckevin.finops.domain.service.Hierarchie;
import com.mckevin.finops.domain.service.MoteurRepartition;

import java.math.BigDecimal;
import java.time.YearMonth;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

public class ServiceReferentiel implements GererReferentielUseCase {

    private final ReferentielRepository repository;
    private final MoteurRepartition moteur;
    private final SourceConsommation source;

    public ServiceReferentiel(ReferentielRepository repository, MoteurRepartition moteur, SourceConsommation source) {
        this.repository = repository;
        this.moteur = moteur;
        this.source = source;
    }

    @Override
    public CentreDeCout enregistrerCentre(CentreDeCout centre) {
        Hierarchie.verifier(centre, indexCentres());
        return repository.enregistrerCentre(centre);
    }

    @Override
    public List<CentreDeCout> listerCentres() {
        return repository.centres();
    }

    @Override
    public Budget definirBudget(Budget budget) {
        exigerCentre(budget.codeCentre());
        return repository.enregistrerBudget(budget);
    }

    @Override
    public List<Budget> listerBudgets(YearMonth mois) {
        return repository.budgets(mois);
    }

    @Override
    public EtatBudget evaluerBudget(String codeCentre, YearMonth mois, BigDecimal consomme) {
        Budget b = repository.budget(codeCentre, mois)
                .orElseThrow(() -> new RessourceIntrouvableException("Budget", codeCentre + " " + mois));
        return etat(b, consomme);
    }

    @Override
    public List<EtatBudget> etatsDuMois(YearMonth mois) {
        return repository.budgets(mois).stream().map(b -> etat(b, null)).toList();
    }

    private EtatBudget etat(Budget b, BigDecimal fourni) {
        BigDecimal consomme = fourni != null ? fourni
                : source.consommation(b.codeCentre(), b.mois()).orElse(BigDecimal.ZERO);
        return new EtatBudget(b, consomme, b.tauxConsommation(consomme), b.niveau(consomme));
    }

    @Override
    public RegleRefacturation enregistrerRegle(RegleRefacturation regle) {
        for (QuotePart q : regle.quotesParts()) {
            exigerCentre(q.codeCentre());
        }
        return repository.enregistrerRegle(regle);
    }

    @Override
    public List<RegleRefacturation> listerRegles() {
        return repository.regles();
    }

    @Override
    public List<Allocation> simulerRepartition(String codeRessource, BigDecimal cout) {
        RegleRefacturation regle = repository.regle(codeRessource)
                .orElseThrow(() -> new RessourceIntrouvableException("Règle", codeRessource));
        return moteur.repartir(cout, regle);
    }

    private Map<String, CentreDeCout> indexCentres() {
        return repository.centres().stream().collect(Collectors.toMap(CentreDeCout::code, Function.identity()));
    }

    private void exigerCentre(String code) {
        if (!indexCentres().containsKey(code)) {
            throw new RegleMetierException("Centre de coût inconnu : " + code);
        }
    }
}
