-- SQLite SQL, used by build_adoption.py after CSV ingestion and activity aggregation.
-- Grain: student-module-presentation. Keep identity joins local; publish grouped counts only.
CREATE VIEW cohort_fact AS
SELECT s.code_module AS module, s.code_presentation AS presentation, s.region,
       s.id_student, s.final_result, r.date_registration, r.date_unregistration,
       CASE WHEN r.date_registration <= 0
                 AND (r.date_unregistration IS NULL OR r.date_unregistration >= 0)
            THEN 1 ELSE 0 END AS eligible,
       COALESCE(a.w1,0) AS w1, COALESCE(a.w2,0) AS w2,
       COALESCE(a.w3,0) AS w3, COALESCE(a.w4,0) AS w4,
       COALESCE(a.w5,0) AS w5, COALESCE(a.w6,0) AS w6,
       COALESCE(a.w7,0) AS w7, COALESCE(a.w8,0) AS w8,
       COALESCE(a.w9,0) AS w9, COALESCE(a.w10,0) AS w10,
       COALESCE(a.w11,0) AS w11, COALESCE(a.w12,0) AS w12,
       COALESCE(a.active28,0) AS active28,
       COALESCE(a.clicks28,0) AS clicks28,
       a.first_day,
       CASE WHEN s.final_result='Withdrawn' THEN 1 ELSE 0 END AS withdrawn,
       CASE WHEN r.date_unregistration < 0 THEN 1 ELSE 0 END AS prestart_withdrawal,
       CASE WHEN r.date_registration IS NULL THEN 1 ELSE 0 END AS missing_registration
FROM student_info s
LEFT JOIN registration r USING(code_module,code_presentation,id_student)
LEFT JOIN activity a USING(code_module,code_presentation,id_student);
CREATE VIEW cohort_summary AS
SELECT module,presentation,region,
 COUNT(*) AS registrations, SUM(eligible) AS eligible,
 SUM(CASE WHEN eligible=1 THEN w1 ELSE 0 END) AS activated,
 SUM(CASE WHEN eligible=1 THEN active28 ELSE 0 END) AS adopted28,
 SUM(CASE WHEN eligible=1 AND w1=1 THEN w4 ELSE 0 END) AS retained4,
 SUM(withdrawn) AS withdrawn, SUM(prestart_withdrawal) AS prestart_withdrawal,
 SUM(missing_registration) AS missing_registration,
 SUM(CASE WHEN eligible=1 THEN clicks28 ELSE 0 END) AS clicks28,
 SUM(CASE WHEN eligible=1 AND first_day IS NOT NULL THEN first_day ELSE 0 END) AS first_day_sum,
 SUM(CASE WHEN eligible=1 AND first_day IS NOT NULL THEN 1 ELSE 0 END) AS first_day_count,
 SUM(CASE WHEN eligible=1 AND w1=1 THEN withdrawn ELSE 0 END) AS withdrawn_activated,
 SUM(CASE WHEN eligible=1 AND w1=0 THEN withdrawn ELSE 0 END) AS withdrawn_unactivated
FROM cohort_fact GROUP BY module,presentation,region;
