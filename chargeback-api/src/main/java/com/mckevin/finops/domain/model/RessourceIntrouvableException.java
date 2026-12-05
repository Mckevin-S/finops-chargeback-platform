package com.mckevin.finops.domain.model;

public class RessourceIntrouvableException extends RuntimeException {
    public RessourceIntrouvableException(String type, String code) {
        super(type + " introuvable : " + code);
    }
}
