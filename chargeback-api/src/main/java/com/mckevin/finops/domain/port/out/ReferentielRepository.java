package com.mckevin.finops.domain.port.out;

import com.mckevin.finops.domain.model.Budget;
import com.mckevin.finops.domain.model.CentreDeCout;
import com.mckevin.finops.domain.model.RegleRefacturation;

import java.time.YearMonth;
import java.util.List;
import java.util.Optional;

public interface ReferentielRepository {
    CentreDeCout enregistrerCentre(CentreDeCout centre);

    List<CentreDeCout> centres();

    Budget enregistrerBudget(Budget budget);

    Optional<Budget> budget(String codeCentre, YearMonth mois);

    List<Budget> budgets(YearMonth mois);

    RegleRefacturation enregistrerRegle(RegleRefacturation regle);

    Optional<RegleRefacturation> regle(String codeRessource);

    List<RegleRefacturation> regles();
}
