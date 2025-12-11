#Marianna Matousek
#11/2/2025

#integrating clean data into a duckdb database
#maybe not necessary but I want to practice SQL

source("R/00_setup.R") #should have library(duckdb) and library(DBI)


#set up connection
con<- dbConnect(duckdb(),"db/migration.duckdb", read_only = FALSE)

#create tables from my csvs
dbExecute(con, "CREATE TABLE inflow AS SELECT * FROM read_csv_auto('data/processed/inflow.csv')")

dbExecute(con, "CREATE TABLE outflow AS SELECT * FROM read_csv_auto('data/processed/outflow.csv')")


dbExecute(con, "CREATE TABLE years AS SELECT * FROM read_csv_auto('data/processed/years.csv')")


dbExecute(con, "CREATE TABLE pairwise_flows AS SELECT * FROM read_csv_auto('data/processed/pairwise_flows.csv')")


dbExecute(con, "CREATE TABLE household_netflow AS SELECT * FROM read_csv_auto('data/processed/netflow_n1.csv')")

#closing connection
dbDisconnect(con,shutdown=TRUE)


