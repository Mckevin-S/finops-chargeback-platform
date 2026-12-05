package com.mckevin.finops.domain.model;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.YearMonth;
import java.util.Objects;

/**
 * Budget mensuel d'un centre de coût, avec un seuil d'alerte en % du budget.
 */
public record Budget(String codeCentre, YearMonth mois, BigDecimal montant, int seuilAlertePourcent) {

    public Budget {
        Objects.requireNonNull(codeCentre, "codeCentre");
        Objects.requireNonNull(mois, "mois");
        if (montant == null || montant.signum() <= 0) {
            throw new RegleMetierException("Le budget doit être strictement positif");
        }
        if (montant.scale() > 2) {
            throw new RegleMetierException("Le budget s'exprime au centime près");
        }
        if (seuilAlertePourcent < 50 || seuilAlertePourcent > 100) {
            throw new RegleMetierException("Le seuil d'alerte doit être compris entre 50 et 100 %");
        }
    }

    /** Taux de consommation en %, arrondi à 0,01. */
    public BigDecimal tauxConsommation(BigDecimal consomme) {
        return consomme.multiply(BigDecimal.valueOf(100)).divide(montant, 2, RoundingMode.HALF_UP);
    }

    /** NORMAL sous le seuil, ALERTE à partir du seuil, DEPASSEMENT strictement au-delà de 100 %. */
    public NiveauAlerte niveau(BigDecimal consomme) {
        if (consomme == null || consomme.signum() < 0) {
            throw new RegleMetierException("La consommation doit être positive ou nulle");
        }
        if (consomme.compareTo(montant) > 0) {
            return NiveauAlerte.DEPASSEMENT;
        }
        BigDecimal seuil = montant.multiply(BigDecimal.valueOf(seuilAlertePourcent)).divide(BigDecimal.valueOf(100));
        return consomme.compareTo(seuil) >= 0 ? NiveauAlerte.ALERTE : NiveauAlerte.NORMAL;
    }
}
