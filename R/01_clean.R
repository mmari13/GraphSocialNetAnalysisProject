#Marianna Matousek
#11/1/2025
#importing and cleaning the raw migration data

source("R/00_setup.R")
source("R/helpers.R")

#make a table for IRS year file codes from filing years 2017-18 to 2021-22
years_dict <-make_year_code_dict(1718,2122) 

#get stateinflow and outflow file names lists from directory
inflow_file_list <-list.files(path = "data/interim", pattern = "stateinflow.*\\.csv$", full.names = TRUE)

outflow_file_list <-list.files(path = "data/interim", pattern = "stateoutflow.*\\.csv$", full.names = TRUE)


#get year code like '1718' out of file path 
#will be used when importing inflow/outflow files
get_year_code <- function(path){
  f_name = basename(path) #returns file name no directory
  return(as.character(parse_number(f_name))) #extract number but make it <chr> so its compatible with year dictionary table
}

#load all stateinflow csv's
inflow <- inflow_file_list %>%
  lapply(function(file_path){ #lapply means do this function for every element in inflow_files
    read_csv(file_path, show_col_types = FALSE) %>% #read_csv don't print col_types message for each
      mutate( #adding two columns to data
        year_code = get_year_code(file_path),
        flow_type = "inflow",
        source_file = basename(file_path) #adding filename because i got unexpected number of observations after cleaning
      )
  })%>% bind_rows() #passes the list of tibbles from lapply to bind_rows() function and bind them into one tibble




#load all stateoutflow csv
outflow <- outflow_file_list %>%
  lapply(function(file_path){ #lapply means do this function for every element in inflow_files
    read_csv(file_path, show_col_types = FALSE) %>% #read_csv don't print col_types message for each
      mutate( #adding two columns to data
        year_code = get_year_code(file_path),
        flow_type = "outflow",
        source_file=basename(file_path) 
      )
  })%>% bind_rows() #passes the list of tibbles from lapply to bind_rows() function and bind them into one tibble


#exclude summary rows about state migration totals and us and foreign migration
inflow_removedSUM <- inflow %>% 
  filter(
    !y1_statefips %in% c("96","97","98", "57") #excluding from origin state
  )


#exclude summary rows about state migration totals and us and foreign migration
outflow_removedSUM <- outflow %>% 
  filter(
    !y2_statefips %in% c("96","97","98","57") #excluding from destination state
  )



#exclude all rows that "self loop", ie remove "Non-Migrant" totals
#keep only the rows where origin and destination state codes are different
inflow_clean <- inflow_removedSUM %>% 
  filter(y1_statefips!=y2_statefips)

outflow_clean <-outflow_removedSUM %>% 
  filter(y1_statefips !=y2_statefips)

#Checking unique name and we can see that we have 51 unique names, 50 states plus district of columbia
in_unique_names<-inflow_clean%>%distinct(y1_state_name) %>% arrange(y1_state_name)
out_unique_names<-inflow_clean%>%distinct(y1_state_name) %>% arrange(y1_state_name)

#Save cleaned data in csv
write_csv(inflow_clean, "data/processed/inflow.csv")

write_csv(outflow_clean, "data/processed/outflow.csv")

write_csv(years_dict, "data/processed/years.csv")