#creates a reference table of years based on irs migration file codes ("1718migrationdata")
#given the years from the earliest file and years from the latest file 
#only for years 2000+
make_year_code_dict <- function(start_code, end_code){
  #convert codes to numeric years to figure across how many years we're working with
  start_y <- as.integer(substr(start_code,1,2))+2000 #extract the earliest year
  end_y <-as.integer(substr(end_code,3,4)) + 2000 #extract latest year
  
  #generate all origin years, the last origin year will be 1 before the last year
  years <- seq(start_y, end_y -1)
  
  #create dataframe 
  df <- data.frame(
    file_code = paste0(years%%100,(years+1)%%100), #concatinate two strings no space
    origin_y = years,
    destination_y = years +1,
    expanded_code = paste0(years, "-", years +1)
  )
  return(df)
} 


