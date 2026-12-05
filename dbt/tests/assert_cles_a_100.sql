select ressource, sum(pourcentage) as total from {{ ref('cle_repartition') }} group by ressource having sum(pourcentage) <> 100
