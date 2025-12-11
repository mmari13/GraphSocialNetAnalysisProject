#Marianna Matousek
#11/2/2025
#add/create tables based on original clean table data created in duckdb_init 
#existing tables: inflow, outflow, years
#this file added: state_lookup,flows_merged




source("R/00_setup.R") 


#create connection with database
con <-dbConnect(duckdb(), dbdir ="db/migration.duckdb", read_only=FALSE)


#state fips and state name/abbr are the same for both inflwo and outflow

#creating a lookup table with statefip, state name and state abbr ("OH")
dbExecute(con, "
          CREATE OR REPLACE TABLE state_lookup AS
          SELECT DISTINCT 
          y1_statefips AS statefips,
          y1_state_name AS state_name,
          y1_state AS state_abbr
          FROM inflow
          ")


#this ended up not working for me so i did it in R instead in 31_net_transform.R
# dbExecute(con , "
#           CREATE OR REPLACE TABLE net_inflow AS --create temporary table flows
#           WITH flows AS(
#           SELECT
#           year_code,
#           y1_statefips AS origin_fips,
#           y2_statefips AS dest_fips,
#           n1,
#           n2,
#           AGI
#           FROM inflow
#           )
#           SELECT
#           f1.year_code, -- make two copies of flows and split by direction pairs
#           f1.origin_fips,
#           f1.dest_fips,
#           f1.n1 AS n1_ab, -- A -> B
#           f1.n2 AS n2_ab,
#           f1.AGI AS agi_ab,
#           f2.n1 AS n1_ba, -- B -> A
#           f2.n2 as n2_ba,
#           f2.AGI AS agi_ba
#           from flows f1
#           JOIN flows f2 -- we confirmed that there is full bidirecional data 51*51-51diagonals*5 years of data equals 12750
#           ON f1.year_code = f2.year_code --join rows that match year codes, and their origin fips are same as their dest_fips and the destination fips are same as origin_fips
#           AND f1.origin_fips = f2.dest_fips 
#           AND f1.dest_fips = f2.origin_fips -- at this point we have the same number of rows as original we have just places 3 more columns with n1 n2 and agi data from the oposite direction 
#           WHERE f1.n2 == f2.n2 --keep rows where inflow and outflow are the same?
#           ")
# 


#net_inflow <- tbl(con,"net_inflow") %>% arrange(origin_fips) %>% collect()

#inflow <- tbl(con,"inflow") %>% arrange(y1_statefips) %>% collect()
#inflow_check <- inflow %>% filter(y1_statefips %in% c("10", "46"), y2_statefips %in% c("10","46"))

#check <- net_inflow %>% filter(origin_fips %in% c("01","02") , dest_fips %in% c("01","02"), year_code == 2021)

#disconnect from db
dbDisconnect(con,shutdown=TRUE)