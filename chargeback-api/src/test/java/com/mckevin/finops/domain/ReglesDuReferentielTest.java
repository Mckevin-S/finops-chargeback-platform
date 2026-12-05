package com.mckevin.finops.domain;

import com.mckevin.finops.domain.model.Budget;
import com.mckevin.finops.domain.model.CentreDeCout;
import com.mckevin.finops.domain.model.NiveauAlerte;
import com.mckevin.finops.domain.model.QuotePart;
import com.mckevin.finops.domain.model.RegleMetierException;
import com.mckevin.finops.domain.model.RegleRefacturation;
import com.mckevin.finops.domain.service.Hierarchie;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import java.math.BigDecimal;
import java.time.YearMonth;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class ReglesDuReferentielTest {

    private static final YearMonth MARS = YearMonth.of(2027, 3);

    @ParameterizedTest(name = "consommé {0} € sur 10 000 € (seuil 80 %) → {1}")
    @CsvSource({"0, NORMAL", "7999.99, NORMAL", "8000, ALERTE", "10000, ALERTE", "10000.01, DEPASSEMENT"})
    @DisplayName("niveau d'alerte aux bornes")
    void niveauxAuxBornes(String consomme, NiveauAlerte attendu) {
        Budget b = new Budget("CREDIT", MARS, new BigDecimal("10000"), 80);
        assertThat(b.niveau(new BigDecimal(consomme))).isEqualTo(attendu);
    }

    @Test
    void tauxDeConsommation() {
        Budget b = new Budget("CREDIT", MARS, new BigDecimal("3000"), 80);
        assertThat(b.tauxConsommation(new BigDecimal("1000"))).isEqualByComparingTo("33.33");
    }

    @Test
    void budgetInvalide() {
        assertThatThrownBy(() -> new Budget("C", MARS, BigDecimal.ZERO, 80)).isInstanceOf(RegleMetierException.class);
        assertThatThrownBy(() -> new Budget("C", MARS, BigDecimal.TEN, 49)).isInstanceOf(RegleMetierException.class);
        assertThatThrownBy(() -> new Budget("C", MARS, new BigDecimal("1.001"), 80)).isInstanceOf(RegleMetierException.class);
    }

    @Test
    @DisplayName("la somme des quotes-parts doit faire exactement 100 %")
    void sommeDesParts() {
        assertThatThrownBy(() -> new RegleRefacturation("licence-sast", null,
                List.of(new QuotePart("A", new BigDecimal("50")), new QuotePart("B", new BigDecimal("49.99")))))
                .isInstanceOf(RegleMetierException.class).hasMessageContaining("99.99");
    }

    @Test
    void doublonEtCentreUnique() {
        assertThatThrownBy(() -> new RegleRefacturation("x", null,
                List.of(new QuotePart("A", new BigDecimal("50")), new QuotePart("A", new BigDecimal("50")))))
                .hasMessageContaining("double");
        assertThatThrownBy(() -> new RegleRefacturation("x", null, List.of(new QuotePart("A", new BigDecimal("100")))))
                .hasMessageContaining("deux centres");
    }

    @Test
    void formatsDesCodes() {
        assertThatThrownBy(() -> new CentreDeCout("credit", "Crédit", "Banque", null)).isInstanceOf(RegleMetierException.class);
        assertThatThrownBy(() -> new RegleRefacturation("Cluster K8S", null, List.of())).isInstanceOf(RegleMetierException.class);
    }

    @Test
    @DisplayName("hiérarchie : parent inconnu, cycle et profondeur refusés")
    void hierarchie() {
        var racine = new CentreDeCout("GROUPE", "Groupe", "Holding", null);
        var detail = new CentreDeCout("BDD", "Banque de détail", "Banque de détail", "GROUPE");
        var existants = Map.of("GROUPE", racine, "BDD", detail);

        Hierarchie.verifier(new CentreDeCout("CREDIT", "Crédit", "Banque de détail", "BDD"), existants);

        assertThatThrownBy(() -> Hierarchie.verifier(new CentreDeCout("X", "X", "M", "INCONNU"), existants))
                .hasMessageContaining("inconnu");
        // GROUPE devient enfant de BDD, qui est enfant de GROUPE : cycle
        assertThatThrownBy(() -> Hierarchie.verifier(new CentreDeCout("GROUPE", "Groupe", "Holding", "BDD"), existants))
                .hasMessageContaining("Cycle");

        var profond = new java.util.HashMap<String, CentreDeCout>();
        String parent = null;
        for (int i = 1; i <= 5; i++) {
            profond.put("N" + i, new CentreDeCout("N" + i, "N", "M", parent));
            parent = "N" + i;
        }
        assertThatThrownBy(() -> Hierarchie.verifier(new CentreDeCout("N6", "N", "M", "N5"), profond))
                .hasMessageContaining("5 niveaux");
    }
}
