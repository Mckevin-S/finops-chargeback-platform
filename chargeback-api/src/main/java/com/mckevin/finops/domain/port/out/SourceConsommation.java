package com.mckevin.finops.domain.port.out;

import java.math.BigDecimal;
import java.time.YearMonth;
import java.util.Optional;

/** Consommation réelle d'un centre sur un mois, issue des factures importées (billing-ingest). */
@FunctionalInterface
public interface SourceConsommation {
    Optional<BigDecimal> consommation(String codeCentre, YearMonth mois);
}
