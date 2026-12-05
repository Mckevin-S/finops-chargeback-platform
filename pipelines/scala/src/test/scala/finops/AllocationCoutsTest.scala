package finops

import org.apache.spark.sql.SparkSession
import org.scalatest.funsuite.AnyFunSuite

class AllocationCoutsTest extends AnyFunSuite {

  private lazy val spark = SparkSession.builder().master("local[1]").appName("tests")
    .config("spark.ui.enabled", "false").getOrCreate()

  test("un tiers chacun : le centime restant va au plus fort reste et la somme est exacte") {
    import spark.implicits._
    val couts = Seq(("2027-03", "cluster-k8s-prod", BigDecimal("100.00"))).toDF("mois", "ressource", "cout_eur")
      .selectExpr("mois", "ressource", "cast(cout_eur as decimal(14,2)) as cout_eur")
    val regles = Seq(("cluster-k8s-prod", "A", 33.33), ("cluster-k8s-prod", "B", 33.33), ("cluster-k8s-prod", "C", 33.34))
      .toDF("ressource", "centre_cout", "pourcentage")

    val r = AllocationCouts.allouer(couts, regles).orderBy("centre_cout").collect()
      .map(l => l.getAs[String]("centre_cout") -> BigDecimal(l.getAs[java.math.BigDecimal]("cout_alloue"))).toMap

    assert(r == Map("A" -> BigDecimal("33.33"), "B" -> BigDecimal("33.33"), "C" -> BigDecimal("33.34")))
    assert(r.values.sum == BigDecimal("100.00"))
  }

  test("70/30 sur 12 345,67 € : 8 641,97 € et 3 703,70 €") {
    import spark.implicits._
    val couts = Seq(("2027-03", "r", BigDecimal("12345.67"))).toDF("mois", "ressource", "cout_eur")
      .selectExpr("mois", "ressource", "cast(cout_eur as decimal(14,2)) as cout_eur")
    val regles = Seq(("r", "CREDIT", 70.0), ("r", "MARCHES", 30.0)).toDF("ressource", "centre_cout", "pourcentage")
    val r = AllocationCouts.allouer(couts, regles).collect()
      .map(l => l.getAs[String]("centre_cout") -> BigDecimal(l.getAs[java.math.BigDecimal]("cout_alloue"))).toMap
    assert(r == Map("CREDIT" -> BigDecimal("8641.97"), "MARCHES" -> BigDecimal("3703.70")))
  }
}
