-- Coût refacturé à chaque centre : coûts directs + part des ressources partagées (clé de répartition).
-- La part allouée vient du job Scala quand il a tourné ; sinon elle est recalculée ici au prorata (arrondi au centime).
with directs as (
    select mois, centre_cout, cout_eur from {{ ref('stg_cout_par_centre') }} where centre_cout <> 'PARTAGE'
),
alloues as (
    select p.mois, r.centre_cout, round(p.cout_eur * r.pourcentage / 100, 2) as cout_eur
    from {{ ref('stg_couts_partages') }} p
    join {{ ref('cle_repartition') }} r using (ressource)
)
select mois, centre_cout, sum(cout_eur) as cout_refacture
from (select * from directs union all select * from alloues) t
group by mois, centre_cout
