-- Contrôles Impala (chaque requête doit renvoyer 0 ligne).
INVALIDATE METADATA finops.lignes_focus;
INVALIDATE METADATA finops.cout_par_centre;
INVALIDATE METADATA finops.cout_alloue;

-- 1. Rapprochement : total des lignes FOCUS = total du mart par centre
SELECT l.mois, l.total, m.total
FROM (SELECT mois, SUM(cout_eur) AS total FROM finops.lignes_focus GROUP BY mois) l
JOIN (SELECT mois, SUM(cout_eur) AS total FROM finops.cout_par_centre GROUP BY mois) m ON l.mois = m.mois
WHERE ABS(l.total - m.total) > 0.01;

-- 2. Allocation exacte : somme allouée = coût partagé, par ressource et par mois
SELECT a.mois, a.ressource, a.total_alloue, p.total_partage
FROM (SELECT mois, ressource, SUM(cout_alloue) AS total_alloue FROM finops.cout_alloue GROUP BY mois, ressource) a
JOIN (SELECT mois, ressource, SUM(cout_eur) AS total_partage FROM finops.lignes_focus
      WHERE centre_cout = 'PARTAGE' GROUP BY mois, ressource) p
  ON a.mois = p.mois AND a.ressource = p.ressource
WHERE a.total_alloue <> p.total_partage;

-- 3. Part non attribuée supérieure à 5 % du mois (étiquetage à corriger)
SELECT mois, SUM(CASE WHEN centre_cout = 'NON-ATTRIBUE' THEN cout_eur ELSE 0 END) / SUM(cout_eur) AS part
FROM finops.lignes_focus GROUP BY mois
HAVING SUM(CASE WHEN centre_cout = 'NON-ATTRIBUE' THEN cout_eur ELSE 0 END) / SUM(cout_eur) > 0.05;
