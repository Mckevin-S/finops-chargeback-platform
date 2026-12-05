package com.mckevin.finops.domain.model;

import java.math.BigDecimal;

public record Allocation(String codeCentre, BigDecimal pourcentage, BigDecimal montant) { }
