select mois, ressource, cast(cout_eur as decimal(14, 2)) as cout_eur
from {{ source_parquet('marts/couts_partages') }}
