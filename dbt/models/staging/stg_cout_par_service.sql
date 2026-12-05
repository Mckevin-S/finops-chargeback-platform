select mois, fournisseur, service, cast(cout_eur as decimal(14, 2)) as cout_eur
from {{ source_parquet('marts/cout_par_service') }}
