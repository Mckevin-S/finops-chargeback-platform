{# Lit un jeu Parquet du lakehouse : fichier local (DuckDB) ou table Unity Catalog (Databricks). #}
{% macro source_parquet(chemin) -%}
  {%- if target.type == 'duckdb' -%}
    read_parquet('{{ var("lake_root") }}/{{ chemin }}/*.parquet')
  {%- else -%}
    parquet.`{{ var("lake_root") }}/{{ chemin }}`
  {%- endif -%}
{%- endmacro %}
