package com.mckevin.finops.adapter.out.persistence;

import jakarta.persistence.CollectionTable;
import jakarta.persistence.Column;
import jakarta.persistence.ElementCollection;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.OrderColumn;
import jakarta.persistence.Table;

import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "regle_refacturation")
class RegleEntity {
    @Id
    @Column(name = "code_ressource", length = 60)
    String codeRessource;

    @Column(length = 300)
    String description;

    @ElementCollection(fetch = FetchType.EAGER)
    @CollectionTable(name = "quote_part", joinColumns = @JoinColumn(name = "code_ressource"))
    @OrderColumn(name = "rang")
    List<QuotePartEmbeddable> quotesParts = new ArrayList<>();

    protected RegleEntity() { }

    RegleEntity(String codeRessource) {
        this.codeRessource = codeRessource;
    }
}
