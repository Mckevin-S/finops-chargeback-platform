-- Rien ne se perd : total refacturé = total facturé (tolérance d'arrondi : 1 centime par centre)
with f as (select mois, sum(cout_eur) as total from {{ ref('stg_cout_par_centre') }} group by mois),
     r as (select mois, sum(cout_refacture) as total, count(*) as n from {{ ref('fct_refacturation') }} group by mois)
select f.mois, f.total, r.total from f join r using (mois) where abs(f.total - r.total) > 0.01 * r.n
