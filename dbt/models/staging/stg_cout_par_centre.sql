select mois, centre_cout, cast(cout_eur as decimal(14, 2)) as cout_eur, nb_lignes
from {{ source_parquet('marts/cout_par_centre') }}
