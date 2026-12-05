package com.mckevin.finops.adapter.in.web;

import com.mckevin.finops.adapter.in.web.ReferentielDtos.BudgetRequete;
import com.mckevin.finops.adapter.in.web.ReferentielDtos.CentreRequete;
import com.mckevin.finops.adapter.in.web.ReferentielDtos.RegleRequete;
import com.mckevin.finops.adapter.in.web.ReferentielDtos.SimulationRequete;
import com.mckevin.finops.domain.model.Allocation;
import com.mckevin.finops.domain.model.Budget;
import com.mckevin.finops.domain.model.CentreDeCout;
import com.mckevin.finops.domain.model.QuotePart;
import com.mckevin.finops.domain.model.RegleRefacturation;
import com.mckevin.finops.domain.port.in.GererReferentielUseCase;
import com.mckevin.finops.domain.port.in.GererReferentielUseCase.EtatBudget;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import java.math.BigDecimal;
import java.time.YearMonth;
import java.util.List;

@RestController
@RequestMapping("/api")
class ReferentielController {

    private final GererReferentielUseCase useCase;

    ReferentielController(GererReferentielUseCase useCase) {
        this.useCase = useCase;
    }

    @PostMapping("/centres")
    @ResponseStatus(HttpStatus.CREATED)
    CentreDeCout creerCentre(@Valid @RequestBody CentreRequete r) {
        return useCase.enregistrerCentre(new CentreDeCout(r.code(), r.libelle(), r.metier(), vide(r.codeParent())));
    }

    @GetMapping("/centres")
    List<CentreDeCout> centres() {
        return useCase.listerCentres();
    }

    @PutMapping("/budgets")
    Budget definirBudget(@Valid @RequestBody BudgetRequete r) {
        int seuil = r.seuilAlertePourcent() == null ? 80 : r.seuilAlertePourcent();
        return useCase.definirBudget(new Budget(r.codeCentre(), YearMonth.parse(r.mois()), r.montant(), seuil));
    }

    @GetMapping("/budgets")
    List<Budget> budgets(@RequestParam String mois) {
        return useCase.listerBudgets(YearMonth.parse(mois));
    }

    @GetMapping("/budgets/{codeCentre}/{mois}/etat")
    EtatBudget etat(@PathVariable String codeCentre, @PathVariable String mois,
                    @RequestParam(required = false) BigDecimal consomme) {
        return useCase.evaluerBudget(codeCentre, YearMonth.parse(mois), consomme);
    }

    @GetMapping("/budgets/etats")
    List<EtatBudget> etats(@RequestParam String mois) {
        return useCase.etatsDuMois(YearMonth.parse(mois));
    }

    @PutMapping("/regles")
    RegleRefacturation enregistrerRegle(@Valid @RequestBody RegleRequete r) {
        return useCase.enregistrerRegle(new RegleRefacturation(r.codeRessource(), r.description(),
                r.quotesParts().stream().map(q -> new QuotePart(q.codeCentre(), q.pourcentage())).toList()));
    }

    @GetMapping("/regles")
    List<RegleRefacturation> regles() {
        return useCase.listerRegles();
    }

    @PostMapping("/regles/{codeRessource}/simulation")
    List<Allocation> simuler(@PathVariable String codeRessource, @Valid @RequestBody SimulationRequete r) {
        return useCase.simulerRepartition(codeRessource, r.cout());
    }

    private static String vide(String s) {
        return s == null || s.isBlank() ? null : s;
    }
}
