package com.mckevin.finops.domain.model;

import java.math.BigDecimal;
import java.util.Objects;

public record QuotePart(String codeCentre, BigDecimal pourcentage) {
    public QuotePart {
        Objects.requireNonNull(codeCentre, "codeCentre");
        if (pourcentage == null || pourcentage.signum() <= 0 || pourcentage.compareTo(BigDecimal.valueOf(100)) > 0) {
            throw new RegleMetierException("Une quote-part doit être comprise entre 0 (exclu) et 100 %");
        }
        if (pourcentage.scale() > 2) {
            throw new RegleMetierException("Une quote-part s'exprime avec deux décimales au plus");
        }
    }
}
