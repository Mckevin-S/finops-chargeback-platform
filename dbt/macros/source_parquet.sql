{# Lit un jeu Parquet du lakehouse : fichier (DuckDB), table chargée (PostgreSQL) ou chemin Databricks. #}
{% macro source_parquet(chemin) -%}
  {%- if target.type == 'duckdb' -%}
    read_parquet('{{ var("lake_root") }}/{{ chemin }}/*.parquet')
  {%- elif target.type == 'postgres' -%}
    {#- marts chargés dans le schéma « lake » par charger_postgres.py (marts/x → lake.marts__x) -#}
    lake.{{ chemin | replace('/', '__') }}
  {%- else -%}
    parquet.`{{ var("lake_root") }}/{{ chemin }}`
  {%- endif -%}
{%- endmacro %}
