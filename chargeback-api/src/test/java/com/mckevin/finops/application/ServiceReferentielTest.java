package com.mckevin.finops.application;

import com.mckevin.finops.domain.model.Allocation;
import com.mckevin.finops.domain.model.Budget;
import com.mckevin.finops.domain.model.CentreDeCout;
import com.mckevin.finops.domain.model.NiveauAlerte;
import com.mckevin.finops.domain.model.QuotePart;
import com.mckevin.finops.domain.model.RegleMetierException;
import com.mckevin.finops.domain.model.RegleRefacturation;
import com.mckevin.finops.domain.model.RessourceIntrouvableException;
import com.mckevin.finops.domain.port.out.ReferentielRepository;
import com.mckevin.finops.domain.service.MoteurRepartition;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.time.YearMonth;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class ServiceReferentielTest {

    static class RepoEnMemoire implements ReferentielRepository {
        final Map<String, CentreDeCout> centres = new TreeMap<>();
        final Map<String, Budget> budgets = new TreeMap<>();
        final Map<String, RegleRefacturation> regles = new TreeMap<>();

        public CentreDeCout enregistrerCentre(CentreDeCout c) { centres.put(c.code(), c); return c; }
        public List<CentreDeCout> centres() { return List.copyOf(centres.values()); }
        public Budget enregistrerBudget(Budget b) { budgets.put(b.codeCentre() + b.mois(), b); return b; }
        public Optional<Budget> budget(String c, YearMonth m) { return Optional.ofNullable(budgets.get(c + m)); }
        public List<Budget> budgets(YearMonth m) { return budgets.values().stream().filter(b -> b.mois().equals(m)).toList(); }
        public RegleRefacturation enregistrerRegle(RegleRefacturation r) { regles.put(r.codeRessource(), r); return r; }
        public Optional<RegleRefacturation> regle(String c) { return Optional.ofNullable(regles.get(c)); }
        public List<RegleRefacturation> regles() { return List.copyOf(regles.values()); }
    }

    private final RepoEnMemoire repo = new RepoEnMemoire();
    private final ServiceReferentiel service = new ServiceReferentiel(repo, new MoteurRepartition(),
            (centre, mois) -> centre.equals("CREDIT") ? Optional.of(new BigDecimal("10500.00")) : Optional.empty());
    private static final YearMonth MARS = YearMonth.of(2027, 3);

    @BeforeEach
    void referentiel() {
        service.enregistrerCentre(new CentreDeCout("GROUPE", "Groupe", "Holding", null));
        service.enregistrerCentre(new CentreDeCout("CREDIT", "Crédit", "Banque de détail", "GROUPE"));
        service.enregistrerCentre(new CentreDeCout("MARCHES", "Marchés", "BFI", "GROUPE"));
    }

    @Test
    void budgetSurCentreInconnuRefuse() {
        assertThatThrownBy(() -> service.definirBudget(new Budget("INCONNU", MARS, BigDecimal.TEN, 80)))
                .isInstanceOf(RegleMetierException.class);
    }

    @Test
    void etatDuBudget() {
        service.definirBudget(new Budget("CREDIT", MARS, new BigDecimal("10000"), 80));
        var etat = service.evaluerBudget("CREDIT", MARS, new BigDecimal("8500"));
        assertThat(etat.niveau()).isEqualTo(NiveauAlerte.ALERTE);
        assertThat(etat.tauxConsommation()).isEqualByComparingTo("85.00");
        assertThatThrownBy(() -> service.evaluerBudget("MARCHES", MARS, BigDecimal.ONE))
                .isInstanceOf(RessourceIntrouvableException.class);
    }

    @Test
    void consommationLueDansLesFacturesImportees() {
        service.definirBudget(new Budget("CREDIT", MARS, new BigDecimal("10000"), 80));
        service.definirBudget(new Budget("MARCHES", MARS, new BigDecimal("5000"), 80));
        var etats = service.etatsDuMois(MARS);
        assertThat(etats).extracting(e -> e.budget().codeCentre() + ":" + e.niveau())
                .containsExactly("CREDIT:DEPASSEMENT", "MARCHES:NORMAL");
        assertThat(service.evaluerBudget("CREDIT", MARS, null).consomme()).isEqualByComparingTo("10500");
    }

    @Test
    void regleEtSimulation() {
        service.enregistrerRegle(new RegleRefacturation("cluster-k8s-prod", "Cluster",
                List.of(new QuotePart("CREDIT", new BigDecimal("70")), new QuotePart("MARCHES", new BigDecimal("30")))));
        List<Allocation> a = service.simulerRepartition("cluster-k8s-prod", new BigDecimal("12345.67"));
        assertThat(a).extracting(Allocation::montant)
                .containsExactly(new BigDecimal("8641.97"), new BigDecimal("3703.70"));
        assertThatThrownBy(() -> service.enregistrerRegle(new RegleRefacturation("x", null,
                List.of(new QuotePart("CREDIT", new BigDecimal("50")), new QuotePart("NOPE", new BigDecimal("50"))))))
                .hasMessageContaining("NOPE");
    }
}
