package com.mckevin.finops.domain.service;

import com.mckevin.finops.domain.model.Allocation;
import com.mckevin.finops.domain.model.QuotePart;
import com.mckevin.finops.domain.model.RegleMetierException;
import com.mckevin.finops.domain.model.RegleRefacturation;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * Répartit un coût entre centres selon une règle. Chaque part est arrondie au centime
 * inférieur ; les centimes restants vont aux plus grandes quotes-parts (méthode du plus
 * fort reste), de sorte que la somme refacturée égale exactement le coût facturé.
 */
public final class MoteurRepartition {

    public List<Allocation> repartir(BigDecimal cout, RegleRefacturation regle) {
        if (cout == null || cout.signum() < 0 || cout.scale() > 2) {
            throw new RegleMetierException("Le coût doit être positif et exprimé au centime près");
        }
        List<QuotePart> parts = regle.quotesParts();
        BigDecimal[] montants = new BigDecimal[parts.size()];
        BigDecimal[] restes = new BigDecimal[parts.size()];
        BigDecimal distribue = BigDecimal.ZERO;
        for (int i = 0; i < parts.size(); i++) {
            BigDecimal exact = cout.multiply(parts.get(i).pourcentage()).divide(new BigDecimal("100"));
            montants[i] = exact.setScale(2, RoundingMode.DOWN);
            restes[i] = exact.subtract(montants[i]);
            distribue = distribue.add(montants[i]);
        }
        int centimesRestants = cout.subtract(distribue).movePointRight(2).intValueExact();
        List<Integer> ordre = new ArrayList<>();
        for (int i = 0; i < parts.size(); i++) {
            ordre.add(i);
        }
        ordre.sort(Comparator.<Integer, BigDecimal>comparing(i -> restes[i]).reversed()
                .thenComparing(i -> parts.get(i).pourcentage(), Comparator.reverseOrder())
                .thenComparing(i -> parts.get(i).codeCentre()));
        for (int k = 0; k < centimesRestants; k++) {
            int i = ordre.get(k);
            montants[i] = montants[i].add(new BigDecimal("0.01"));
        }
        List<Allocation> resultat = new ArrayList<>();
        for (int i = 0; i < parts.size(); i++) {
            resultat.add(new Allocation(parts.get(i).codeCentre(), parts.get(i).pourcentage(), montants[i]));
        }
        return resultat;
    }
}
