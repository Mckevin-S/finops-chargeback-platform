package com.mckevin.finops.adapter.out.persistence;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import jakarta.persistence.UniqueConstraint;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

import java.math.BigDecimal;

@Entity
@Table(name = "budget", uniqueConstraints = @UniqueConstraint(columnNames = {"code_centre", "mois"}))
class BudgetEntity {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    Long id;

    @NotNull
    @Column(name = "code_centre", nullable = false, length = 40)
    String codeCentre;

    /** Mois au format AAAA-MM. */
    @Pattern(regexp = "\\d{4}-\\d{2}")
    @Column(nullable = false, length = 7)
    String mois;

    @NotNull
    @Column(nullable = false, precision = 14, scale = 2)
    BigDecimal montant;

    @Min(50) @Max(100)
    @Column(name = "seuil_alerte", nullable = false)
    int seuilAlerte;

    protected BudgetEntity() { }
}
