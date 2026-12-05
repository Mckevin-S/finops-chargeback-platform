package com.mckevin.finops.adapter.out.persistence;

import jakarta.persistence.Column;
import jakarta.persistence.Embeddable;

import java.math.BigDecimal;

@Embeddable
class QuotePartEmbeddable {
    @Column(name = "code_centre", nullable = false, length = 40)
    String codeCentre;

    @Column(nullable = false, precision = 5, scale = 2)
    BigDecimal pourcentage;

    protected QuotePartEmbeddable() { }

    QuotePartEmbeddable(String codeCentre, BigDecimal pourcentage) {
        this.codeCentre = codeCentre;
        this.pourcentage = pourcentage;
    }
}
