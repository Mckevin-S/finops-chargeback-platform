ThisBuild / scalaVersion := "2.12.20"
ThisBuild / organization := "com.mckevin"

lazy val root = (project in file("."))
  .settings(
    name := "allocation-couts",
    version := "0.3.0",
    libraryDependencies ++= Seq(
      "org.apache.spark" %% "spark-sql" % "3.5.4" % Provided,
      "org.scalatest" %% "scalatest" % "3.2.19" % Test
    ),
    Test / fork := true,
    Test / javaOptions ++= Seq("--add-opens=java.base/sun.nio.ch=ALL-UNNAMED", "--add-opens=java.base/java.lang=ALL-UNNAMED")
  )
