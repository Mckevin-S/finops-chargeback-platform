package com.mckevin.finops.adapter.out.persistence;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import jakarta.validation.constraints.NotBlank;

@Entity
@Table(name = "centre_cout")
class CentreEntity {
    @Id
    @Column(length = 40)
    String code;

    @NotBlank
    @Column(nullable = false, length = 120)
    String libelle;

    @NotBlank
    @Column(nullable = false, length = 80)
    String metier;

    @Column(name = "code_parent", length = 40)
    String codeParent;

    protected CentreEntity() { }

    CentreEntity(String code, String libelle, String metier, String codeParent) {
        this.code = code;
        this.libelle = libelle;
        this.metier = metier;
        this.codeParent = codeParent;
    }
}
