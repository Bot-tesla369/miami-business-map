-- Public totals from the private database. No names, contacts or single-business coordinates.
-- hex_cell(lat, lon) is a Python function (src/build_totals.py): the id of a hexagon about 1 km wide.

-- name: typed
-- One label per business: 7 main niches, or the kind of supplier / professional service.
CREATE TEMP VIEW typed AS
SELECT CASE COALESCE(NULLIF(niche, ''), buyer_type)
         WHEN 'restaurants_cafes' THEN 'Restaurants and cafes'
         WHEN 'beauty_salons_spas' THEN 'Beauty salons and spas'
         WHEN 'contractors_home_services' THEN 'Contractors and home services'
         WHEN 'clinics_dentists' THEN 'Clinics and dentists'
         WHEN 'auto_repair_dealers' THEN 'Auto repair and dealers'
         WHEN 'wholesale_import_export' THEN 'Wholesale, import and export'
         WHEN 'gyms_fitness' THEN 'Gyms and fitness'
         WHEN 'commercial_insurance' THEN 'Insurance agencies'
         WHEN 'accounting_payroll' THEN 'Accounting and tax services'
         WHEN 'marketing_web_agency' THEN 'Marketing and web agencies'
         WHEN 'building_materials' THEN 'Building material suppliers'
         WHEN 'engineering_firm' THEN 'Engineering firms'
         WHEN 'cleaning_signs_printing' THEN 'Cleaning, signs and printing'
         WHEN 'beauty_supplier' THEN 'Beauty suppliers'
         WHEN 'medical_dental_supplier' THEN 'Medical and dental suppliers'
         ELSE 'Other suppliers and services'
       END AS type,
       municipality, no_website, website_down, no_social, is_chain,
       hex_cell(lat, lon) AS cell
FROM businesses;

-- name: by_type
SELECT type,
       COUNT(*) AS businesses,
       SUM(no_website) AS no_website,
       SUM(website_down) AS website_down,
       SUM(no_social) AS no_social,
       SUM(is_chain) AS chains,
       SUM(is_chain * no_website) AS chains_no_website
FROM typed
GROUP BY type
ORDER BY businesses DESC;

-- name: by_type_municipality
SELECT type, municipality, COUNT(*) AS businesses, SUM(no_website) AS no_website
FROM typed
GROUP BY type, municipality
ORDER BY type, businesses DESC;

-- name: by_municipality
SELECT municipality, COUNT(*) AS businesses, SUM(no_website) AS no_website
FROM typed
GROUP BY municipality
ORDER BY businesses DESC;

-- name: cells_all
-- All types together. Cells with fewer than 5 businesses are hidden.
SELECT cell, COUNT(*) AS businesses, SUM(no_website) AS no_website
FROM typed
GROUP BY cell
HAVING COUNT(*) >= 5
ORDER BY businesses DESC;

-- name: cells_area
-- The most common municipality in each cell (used only as a readable place label).
SELECT cell, municipality
FROM (SELECT cell, municipality,
             ROW_NUMBER() OVER (PARTITION BY cell ORDER BY COUNT(*) DESC, municipality) AS position
      FROM typed
      GROUP BY cell, municipality)
WHERE position = 1;

-- name: cells_by_type
-- Hide groups under 5. If the hidden rest of a cell is still 1 to 4 businesses, it could be
-- found by subtraction, so the smallest visible group of that cell is hidden too.
WITH groups AS (
    SELECT cell, type, COUNT(*) AS businesses, SUM(no_website) AS no_website
    FROM typed
    GROUP BY cell, type
),
ranked AS (
    SELECT *,
           SUM(CASE WHEN businesses < 5 THEN businesses ELSE 0 END) OVER (PARTITION BY cell) AS hidden,
           ROW_NUMBER() OVER (PARTITION BY cell, businesses >= 5 ORDER BY businesses, type) AS position
    FROM groups
)
SELECT cell, type, businesses, no_website
FROM ranked
WHERE businesses >= 5
  AND NOT (hidden BETWEEN 1 AND 4 AND position = 1)
ORDER BY cell, type;
