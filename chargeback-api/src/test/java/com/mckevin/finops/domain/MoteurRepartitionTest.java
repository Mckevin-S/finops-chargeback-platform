package com.mckevin.finops.domain;

import com.mckevin.finops.domain.model.Allocation;
import com.mckevin.finops.domain.model.QuotePart;
import com.mckevin.finops.domain.model.RegleMetierException;
import com.mckevin.finops.domain.model.RegleRefacturation;
import com.mckevin.finops.domain.service.MoteurRepartition;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.RepeatedTest;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.util.List;
import java.util.Random;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class MoteurRepartitionTest {

    private final MoteurRepartition moteur = new MoteurRepartition();
    private final Random aleatoire = new Random(42);

    private static RegleRefacturation regle(String... centresEtParts) {
        List<QuotePart> parts = new java.util.ArrayList<>();
        for (int i = 0; i < centresEtParts.length; i += 2) {
            parts.add(new QuotePart(centresEtParts[i], new BigDecimal(centresEtParts[i + 1])));
        }
        return new RegleRefacturation("cluster-k8s-prod", "Cluster mutualisé", parts);
    }

    private static BigDecimal total(List<Allocation> allocations) {
        return allocations.stream().map(Allocation::montant).reduce(BigDecimal.ZERO, BigDecimal::add);
    }

    @Test
    @DisplayName("répartition exacte quand les parts tombent juste")
    void repartitionExacte() {
        List<Allocation> a = moteur.repartir(new BigDecimal("1000.00"), regle("CREDIT", "60", "MARCHES", "40"));
        assertThat(a).extracting(Allocation::montant).containsExactly(new BigDecimal("600.00"), new BigDecimal("400.00"));
    }

    @Test
    @DisplayName("un tiers chacun : le centime restant va au plus fort reste, la somme est exacte")
    void plusFortReste() {
        List<Allocation> a = moteur.repartir(new BigDecimal("100.00"),
                regle("A", "33.33", "B", "33.33", "C", "33.34"));
        assertThat(total(a)).isEqualByComparingTo("100.00");
        assertThat(a).extracting(Allocation::montant)
                .containsExactly(new BigDecimal("33.33"), new BigDecimal("33.33"), new BigDecimal("33.34"));
    }

    @Test
    @DisplayName("coût nul : toutes les parts sont nulles")
    void coutNul() {
        assertThat(total(moteur.repartir(new BigDecimal("0.00"), regle("A", "50", "B", "50"))))
                .isEqualByComparingTo("0");
    }

    @RepeatedTest(200)
    @DisplayName("propriété : la somme refacturée égale toujours le coût facturé")
    void sommeToujoursExacte() {
        int n = 2 + aleatoire.nextInt(6);
        int[] bp = new int[n];
        int reste = 10_000;
        for (int i = 0; i < n - 1; i++) {
            bp[i] = 1 + aleatoire.nextInt(reste - (n - 1 - i));
            reste -= bp[i];
        }
        bp[n - 1] = reste;
        String[] args = new String[2 * n];
        for (int i = 0; i < n; i++) {
            args[2 * i] = "C" + i;
            args[2 * i + 1] = BigDecimal.valueOf(bp[i], 2).toPlainString();
        }
        BigDecimal cout = BigDecimal.valueOf(aleatoire.nextInt(10_000_000), 2);
        List<Allocation> a = moteur.repartir(cout, regle(args));
        assertThat(total(a)).isEqualByComparingTo(cout);
        assertThat(a).allSatisfy(x -> assertThat(x.montant().signum()).isGreaterThanOrEqualTo(0));
    }

    @Test
    @DisplayName("coût négatif ou à plus de deux décimales refusé")
    void coutInvalide() {
        RegleRefacturation r = regle("A", "50", "B", "50");
        assertThatThrownBy(() -> moteur.repartir(new BigDecimal("-1"), r)).isInstanceOf(RegleMetierException.class);
        assertThatThrownBy(() -> moteur.repartir(new BigDecimal("1.001"), r)).isInstanceOf(RegleMetierException.class);
    }
}
