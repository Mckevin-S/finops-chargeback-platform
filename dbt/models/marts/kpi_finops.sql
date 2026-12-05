-- Indicateurs mensuels : total, part non attribuée (qualité de l'étiquetage), part mutualisée
select
    c.mois,
    sum(c.cout_eur)                                                         as cout_total,
    round(sum(case when c.centre_cout = 'NON-ATTRIBUE' then c.cout_eur else 0 end) / nullif(sum(c.cout_eur), 0), 4)
                                                                            as part_non_attribuee,
    round(sum(case when c.centre_cout = 'PARTAGE' then c.cout_eur else 0 end) / nullif(sum(c.cout_eur), 0), 4)
                                                                            as part_mutualisee
from {{ ref('stg_cout_par_centre') }} c
group by c.mois
