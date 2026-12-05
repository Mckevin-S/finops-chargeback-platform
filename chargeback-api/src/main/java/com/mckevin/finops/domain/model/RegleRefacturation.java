package com.mckevin.finops.domain.model;

import java.math.BigDecimal;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Pattern;

/**
 * Clé de répartition d'une ressource partagée (cluster, licence, réseau…) entre centres de coût.
 * Invariants : au moins deux centres, aucun doublon, somme des quotes-parts = 100 %.
 */
public record RegleRefacturation(String codeRessource, String description, List<QuotePart> quotesParts) {

    private static final Pattern FORMAT = Pattern.compile("[a-z0-9]+(-[a-z0-9]+)*");
    private static final BigDecimal CENT = new BigDecimal("100");

    public RegleRefacturation {
        if (codeRessource == null || !FORMAT.matcher(codeRessource).matches()) {
            throw new RegleMetierException("Code de ressource invalide : minuscules, chiffres et tirets");
        }
        if (quotesParts == null || quotesParts.size() < 2) {
            throw new RegleMetierException("Une ressource partagée se répartit sur au moins deux centres");
        }
        Set<String> vus = new HashSet<>();
        BigDecimal total = BigDecimal.ZERO;
        for (QuotePart q : quotesParts) {
            if (!vus.add(q.codeCentre())) {
                throw new RegleMetierException("Centre en double dans la règle : " + q.codeCentre());
            }
            total = total.add(q.pourcentage());
        }
        if (total.compareTo(CENT) != 0) {
            throw new RegleMetierException("La somme des quotes-parts doit faire 100 % (actuellement " + total + " %)");
        }
        quotesParts = List.copyOf(quotesParts);
    }
}
