package com.mckevin.finops.adapter.out.persistence;

import com.mckevin.finops.domain.model.Budget;
import com.mckevin.finops.domain.model.CentreDeCout;
import com.mckevin.finops.domain.model.QuotePart;
import com.mckevin.finops.domain.model.RegleRefacturation;
import com.mckevin.finops.domain.port.in.GererReferentielUseCase;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

import java.math.BigDecimal;
import java.time.YearMonth;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest
@Testcontainers
class ReferentielPersistenceIT {

    @Container
    @ServiceConnection
    static PostgreSQLContainer<?> postgres = new PostgreSQLContainer<>("postgres:16-alpine");

    @Autowired
    GererReferentielUseCase useCase;

    @Test
    void referentielCompletPersisteEtRelu() {
        useCase.enregistrerCentre(new CentreDeCout("GROUPE", "Groupe", "Holding", null));
        useCase.enregistrerCentre(new CentreDeCout("CREDIT", "Crédit", "Banque de détail", "GROUPE"));
        useCase.enregistrerCentre(new CentreDeCout("MARCHES", "Marchés", "BFI", "GROUPE"));

        YearMonth mars = YearMonth.of(2027, 3);
        useCase.definirBudget(new Budget("CREDIT", mars, new BigDecimal("10000.00"), 80));
        useCase.definirBudget(new Budget("CREDIT", mars, new BigDecimal("12000.00"), 90)); // mise à jour, pas doublon
        assertThat(useCase.listerBudgets(mars)).singleElement()
                .satisfies(b -> assertThat(b.montant()).isEqualByComparingTo("12000"));

        useCase.enregistrerRegle(new RegleRefacturation("cluster-k8s-prod", "Cluster",
                List.of(new QuotePart("CREDIT", new BigDecimal("70")), new QuotePart("MARCHES", new BigDecimal("30")))));
        // réécriture de la règle avec inversion des centres
        useCase.enregistrerRegle(new RegleRefacturation("cluster-k8s-prod", "Cluster v2",
                List.of(new QuotePart("MARCHES", new BigDecimal("55.5")), new QuotePart("CREDIT", new BigDecimal("44.5")))));

        assertThat(useCase.listerRegles()).singleElement()
                .satisfies(r -> assertThat(r.quotesParts()).extracting(QuotePart::codeCentre)
                        .containsExactly("MARCHES", "CREDIT"));
        assertThat(useCase.simulerRepartition("cluster-k8s-prod", new BigDecimal("1000.00")))
                .extracting(a -> a.montant().toPlainString()).containsExactly("555.00", "445.00");
    }
}
