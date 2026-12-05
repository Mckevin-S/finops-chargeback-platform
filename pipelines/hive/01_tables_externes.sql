-- Tables externes Hive sur les lignes FOCUS et les marts FinOps (Parquet sur HDFS).
CREATE DATABASE IF NOT EXISTS finops LOCATION 'hdfs://namenode:8020/lake';

CREATE EXTERNAL TABLE IF NOT EXISTS finops.lignes_focus (
    fournisseur STRING, compte STRING, service STRING, ressource STRING, region STRING,
    date_facturation DATE, cout_origine DECIMAL(14,4), devise STRING, centre_cout STRING,
    cout_eur DECIMAL(14,2), source STRING, date_chargement DATE
)
PARTITIONED BY (mois STRING)
STORED AS PARQUET
LOCATION 'hdfs://namenode:8020/lake/focus/lignes';
MSCK REPAIR TABLE finops.lignes_focus;

CREATE EXTERNAL TABLE IF NOT EXISTS finops.cout_par_centre (
    mois STRING, centre_cout STRING, cout_eur DECIMAL(14,2), nb_lignes BIGINT
)
STORED AS PARQUET
LOCATION 'hdfs://namenode:8020/lake/marts/cout_par_centre';

CREATE EXTERNAL TABLE IF NOT EXISTS finops.cout_alloue (
    mois STRING, ressource STRING, centre_cout STRING, pourcentage DOUBLE, cout_alloue DECIMAL(14,2)
)
STORED AS PARQUET
LOCATION 'hdfs://namenode:8020/lake/marts/cout_alloue';
