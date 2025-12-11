
perstate_byyear_inflow_count<- dbGetQuery(con,"
           SELECT year_code, y1_state_name as destination_state, COUNT(*) AS num_obs 
           FROM inflow
           GROUP BY year_code, y1_state_name
           ORDER BY year_code
           ")

perstate_byyear_inflow_count

inflow_bystate_byyear <- dbgetQuery(con, "
SELECT year_code, y1_state_name as destination_state, sum(n1) as households_total, sum(n2) as individuals_total
FROM inflow
GROUP BY year_code, y1_state_name
ORDER BY year_code, household_total DESC 
")