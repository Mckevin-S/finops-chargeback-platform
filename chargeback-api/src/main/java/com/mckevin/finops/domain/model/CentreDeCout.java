package com.mckevin.finops.domain.model;

import java.util.regex.Pattern;

/**
 * Centre de coût d'une DSI bancaire (ex. « BDD-CREDIT » rattaché à « BANQUE-DETAIL »).
 *
 * @param code       identifiant métier, majuscules, chiffres et tirets
 * @param libelle    libellé lisible
 * @param metier     ligne métier refacturée (Banque de détail, Marchés…)
 * @param codeParent centre parent, ou null pour une racine
 */
public record CentreDeCout(String code, String libelle, String metier, String codeParent) {

    private static final Pattern FORMAT_CODE = Pattern.compile("[A-Z0-9]+(-[A-Z0-9]+)*");

    public CentreDeCout {
        if (code == null || !FORMAT_CODE.matcher(code).matches() || code.length() > 40) {
            throw new RegleMetierException("Code de centre invalide : majuscules, chiffres et tirets (40 max)");
        }
        if (libelle == null || libelle.isBlank()) {
            throw new RegleMetierException("Le libellé est obligatoire");
        }
        if (metier == null || metier.isBlank()) {
            throw new RegleMetierException("La ligne métier est obligatoire");
        }
        if (code.equals(codeParent)) {
            throw new RegleMetierException("Un centre ne peut pas être son propre parent");
        }
    }
}
