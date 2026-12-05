package com.mckevin.finops.adapter.in.web;

import jakarta.validation.Valid;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

import java.math.BigDecimal;
import java.util.List;

final class ReferentielDtos {
    private ReferentielDtos() { }

    record CentreRequete(@NotBlank @Size(max = 40) String code, @NotBlank @Size(max = 120) String libelle,
                         @NotBlank @Size(max = 80) String metier, @Size(max = 40) String codeParent) { }

    record BudgetRequete(@NotBlank String codeCentre, @NotBlank @Pattern(regexp = "\\d{4}-\\d{2}") String mois,
                         @NotNull @DecimalMin("0.01") BigDecimal montant,
                         @Min(50) @Max(100) Integer seuilAlertePourcent) { }

    record QuotePartRequete(@NotBlank String codeCentre, @NotNull BigDecimal pourcentage) { }

    record RegleRequete(@NotBlank @Size(max = 60) String codeRessource, @Size(max = 300) String description,
                        @NotEmpty List<@Valid QuotePartRequete> quotesParts) { }

    record SimulationRequete(@NotNull @DecimalMin("0") BigDecimal cout) { }
}
