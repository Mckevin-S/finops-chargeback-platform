package com.mckevin.finops.adapter.out.persistence;

import com.mckevin.finops.domain.model.Budget;
import com.mckevin.finops.domain.model.CentreDeCout;
import com.mckevin.finops.domain.model.QuotePart;
import com.mckevin.finops.domain.model.RegleRefacturation;
import com.mckevin.finops.domain.port.out.ReferentielRepository;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

import java.time.YearMonth;
import java.util.List;
import java.util.Optional;

@Component
@Transactional
class ReferentielPersistenceAdapter implements ReferentielRepository {

    private final CentreJpaRepository centres;
    private final BudgetJpaRepository budgets;
    private final RegleJpaRepository regles;

    ReferentielPersistenceAdapter(CentreJpaRepository centres, BudgetJpaRepository budgets, RegleJpaRepository regles) {
        this.centres = centres;
        this.budgets = budgets;
        this.regles = regles;
    }

    @Override
    public CentreDeCout enregistrerCentre(CentreDeCout c) {
        return versDomaine(centres.save(new CentreEntity(c.code(), c.libelle(), c.metier(), c.codeParent())));
    }

    @Override
    @Transactional(readOnly = true)
    public List<CentreDeCout> centres() {
        return centres.findAllByOrderByCodeAsc().stream().map(ReferentielPersistenceAdapter::versDomaine).toList();
    }

    @Override
    public Budget enregistrerBudget(Budget b) {
        BudgetEntity e = budgets.findByCodeCentreAndMois(b.codeCentre(), b.mois().toString())
                .orElseGet(BudgetEntity::new);
        e.codeCentre = b.codeCentre();
        e.mois = b.mois().toString();
        e.montant = b.montant();
        e.seuilAlerte = b.seuilAlertePourcent();
        return versDomaine(budgets.save(e));
    }

    @Override
    @Transactional(readOnly = true)
    public Optional<Budget> budget(String codeCentre, YearMonth mois) {
        return budgets.findByCodeCentreAndMois(codeCentre, mois.toString()).map(ReferentielPersistenceAdapter::versDomaine);
    }

    @Override
    @Transactional(readOnly = true)
    public List<Budget> budgets(YearMonth mois) {
        return budgets.findByMoisOrderByCodeCentreAsc(mois.toString()).stream()
                .map(ReferentielPersistenceAdapter::versDomaine).toList();
    }

    @Override
    public RegleRefacturation enregistrerRegle(RegleRefacturation r) {
        RegleEntity e = regles.findById(r.codeRessource()).orElseGet(() -> new RegleEntity(r.codeRessource()));
        e.description = r.description();
        e.quotesParts.clear();
        r.quotesParts().forEach(q -> e.quotesParts.add(new QuotePartEmbeddable(q.codeCentre(), q.pourcentage())));
        return versDomaine(regles.save(e));
    }

    @Override
    @Transactional(readOnly = true)
    public Optional<RegleRefacturation> regle(String codeRessource) {
        return regles.findById(codeRessource).map(ReferentielPersistenceAdapter::versDomaine);
    }

    @Override
    @Transactional(readOnly = true)
    public List<RegleRefacturation> regles() {
        return regles.findAllByOrderByCodeRessourceAsc().stream().map(ReferentielPersistenceAdapter::versDomaine).toList();
    }

    private static CentreDeCout versDomaine(CentreEntity e) {
        return new CentreDeCout(e.code, e.libelle, e.metier, e.codeParent);
    }

    private static Budget versDomaine(BudgetEntity e) {
        return new Budget(e.codeCentre, YearMonth.parse(e.mois), e.montant, e.seuilAlerte);
    }

    private static RegleRefacturation versDomaine(RegleEntity e) {
        return new RegleRefacturation(e.codeRessource, e.description,
                e.quotesParts.stream().map(q -> new QuotePart(q.codeCentre, q.pourcentage)).toList());
    }
}
