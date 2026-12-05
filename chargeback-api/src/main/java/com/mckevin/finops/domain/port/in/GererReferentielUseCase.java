package com.mckevin.finops.domain.port.in;

import com.mckevin.finops.domain.model.Allocation;
import com.mckevin.finops.domain.model.Budget;
import com.mckevin.finops.domain.model.CentreDeCout;
import com.mckevin.finops.domain.model.NiveauAlerte;
import com.mckevin.finops.domain.model.RegleRefacturation;

import java.math.BigDecimal;
import java.time.YearMonth;
import java.util.List;

public interface GererReferentielUseCase {

    record EtatBudget(Budget budget, BigDecimal consomme, BigDecimal tauxConsommation, NiveauAlerte niveau) { }

    CentreDeCout enregistrerCentre(CentreDeCout centre);

    List<CentreDeCout> listerCentres();

    Budget definirBudget(Budget budget);

    List<Budget> listerBudgets(YearMonth mois);

    /** Consommation fournie, ou lue dans les factures importées quand {@code consomme} est null. */
    EtatBudget evaluerBudget(String codeCentre, YearMonth mois, BigDecimal consomme);

    /** État de tous les budgets du mois, consommation lue dans les factures importées. */
    List<EtatBudget> etatsDuMois(YearMonth mois);

    RegleRefacturation enregistrerRegle(RegleRefacturation regle);

    List<RegleRefacturation> listerRegles();

    List<Allocation> simulerRepartition(String codeRessource, BigDecimal cout);
}
