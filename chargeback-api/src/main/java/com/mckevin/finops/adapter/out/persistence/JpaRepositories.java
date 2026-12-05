package com.mckevin.finops.adapter.out.persistence;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

interface CentreJpaRepository extends JpaRepository<CentreEntity, String> {
    List<CentreEntity> findAllByOrderByCodeAsc();
}

interface BudgetJpaRepository extends JpaRepository<BudgetEntity, Long> {
    Optional<BudgetEntity> findByCodeCentreAndMois(String codeCentre, String mois);

    List<BudgetEntity> findByMoisOrderByCodeCentreAsc(String mois);
}

interface RegleJpaRepository extends JpaRepository<RegleEntity, String> {
    List<RegleEntity> findAllByOrderByCodeRessourceAsc();
}
