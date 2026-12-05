package com.mckevin.finops.domain.service;

import com.mckevin.finops.domain.model.CentreDeCout;
import com.mckevin.finops.domain.model.RegleMetierException;

import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/** Règles de structure de l'arbre des centres de coût. */
public final class Hierarchie {
    private Hierarchie() { }

    /**
     * Vérifie qu'ajouter ou modifier {@code centre} laisse un arbre valide : parent existant,
     * pas de cycle, profondeur maximale de 5 niveaux.
     */
    public static void verifier(CentreDeCout centre, Map<String, CentreDeCout> existants) {
        String parent = centre.codeParent();
        Set<String> parcourus = new HashSet<>();
        parcourus.add(centre.code());
        int profondeur = 1;
        while (parent != null) {
            CentreDeCout p = existants.get(parent);
            if (p == null) {
                throw new RegleMetierException("Centre parent inconnu : " + parent);
            }
            if (!parcourus.add(p.code())) {
                throw new RegleMetierException("Cycle détecté dans la hiérarchie via " + p.code());
            }
            profondeur++;
            if (profondeur > 5) {
                throw new RegleMetierException("La hiérarchie est limitée à 5 niveaux");
            }
            parent = p.codeParent();
        }
    }
}
