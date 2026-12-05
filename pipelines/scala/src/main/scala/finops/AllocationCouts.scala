package finops

import org.apache.spark.sql.expressions.Window
import org.apache.spark.sql.functions._
import org.apache.spark.sql.{DataFrame, SparkSession}

/**
 * Répartit les coûts des ressources partagées entre centres selon les clés de refacturation,
 * au centime près (méthode du plus fort reste) : la somme allouée égale exactement le coût.
 *
 * couts  : mois, ressource, cout_eur (decimal 2)
 * regles : ressource, centre_cout, pourcentage (somme = 100 par ressource)
 */
object AllocationCouts {

  def allouer(couts: DataFrame, regles: DataFrame): DataFrame = {
    val base = couts.join(regles, "ressource")
      .withColumn("exact", col("cout_eur") * col("pourcentage").cast("decimal(7,4)") / lit(100))  // tout en décimal : pas d'erreur d'arrondi binaire
      .withColumn("plancher", floor(col("exact") * 100) / 100)
      .withColumn("reste", col("exact") - col("plancher"))
    val cle = Window.partitionBy("mois", "ressource")
    val restants = round((first("cout_eur").over(cle) - sum("plancher").over(cle)) * 100).cast("int")
    val rang = row_number().over(cle.orderBy(col("reste").desc, col("pourcentage").desc, col("centre_cout")))
    base
      .withColumn("centimes", restants)
      .withColumn("rang", rang)
      .withColumn("cout_alloue", (col("plancher") + when(col("rang") <= col("centimes"), lit(new java.math.BigDecimal("0.01")))
        .otherwise(lit(java.math.BigDecimal.ZERO)))
        .cast("decimal(14,2)"))
      .select("mois", "ressource", "centre_cout", "pourcentage", "cout_alloue")
  }

  def main(args: Array[String]): Unit = {
    val Array(couts, regles, sortie) = args
    val spark = SparkSession.builder().appName("allocation-couts").getOrCreate()
    allouer(spark.read.parquet(couts), spark.read.option("header", "true").option("inferSchema", "true").csv(regles))
      .write.mode("overwrite").parquet(sortie)
    spark.stop()
  }
}
