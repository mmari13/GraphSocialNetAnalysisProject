#Marianna Matousek
#11/10/2025
#making a net table from inflow.csv cleaned in 10_clean.R

source("R/00_setup.R")
source("R/helpers.R")

inflow <- read_csv("data/processed/inflow.csv")


#marking rows that were suppressed t/f (ie state-state migration pairs that have <10 returns, that were marked -1 by IRS)
inflow <- inflow %>% mutate(suppressed = n1 == -1 & n2 == -1 & AGI == -1)
only_supp_in <- inflow %>% filter(suppressed)

#extracting the y1 statefips and y2 state fips for all states that have -1
y1_suppressed <- only_supp_in %>% select(y1_statefips)%>% distinct() %>% pull()

#check for duplicate rows
duplicate <- inflow %>% count(year_code, y1_statefips, y2_statefips) %>% filter(n>1) #there are none




#make a net table, and if encounter a suppressed row the net value for that state pair will be na

#adding three columns that will mark the direction of row and the to and from states
#figure out the min and max of each rows statefips
#rows that are reverse flows of each like OH->FL vs FL->OH will have same min and max fips
#label each row as min to max or max to min to remember the original direction in following steps
inflow_pairs <- inflow %>%
  mutate(
    min_fips = pmin(y1_statefips, y2_statefips), #pmin/max returns a vector of min values for each 'row' between the two columns
    max_fips = pmax(y1_statefips, y2_statefips),
    dir = if_else(y1_statefips == min_fips,"min_to_max", "max_to_min")
  )

#pivot the inflow table wider so we only get one row per state pair instead of two
#intermediary table before we subtract anything 
inflow_wide <- inflow_pairs %>% 
  select(year_code, min_fips, max_fips, dir, n1,n2,AGI, suppressed) %>%
  pivot_wider(
    names_from = dir,
    values_from = c(n1,n2,AGI,suppressed),
    names_glue = "{.value}_{dir}" #takes every column name and attaches the direction suffix to it
  )

#show just suppressed
only_supp_in <- inflow_wide%>% filter(suppressed_min_to_max,suppressed_min_to_max)
#quick logic check to see if number of suppressed still 22
sum(inflow_wide$suppressed_max_to_min) + sum(inflow_wide$suppressed_min_to_max) 

#adding a suppressed column that will be true if either is suppressed and one for true if both suppressed
inflow_wide <- inflow_wide %>% mutate(
  one_suppressed = xor(suppressed_max_to_min, suppressed_min_to_max),
  both_suppressed = suppressed_max_to_min & suppressed_min_to_max,
  tie_break_needed = both_suppressed | (n1_max_to_min == n1_min_to_max))
  
tie_break <- inflow_wide %>% filter(!both_suppressed &(n2_min_to_max == n2_max_to_min) & (n1_min_to_max == n1_max_to_min))


#this was nor relevant in the end:
#lookup table for historical dominance of min_to_max state vs max_to_min state based on n1 over all years of data
#precompute historical majority for tie break reasons 
#make a summary table of historically dominance of either max_to_min or min_to_max n1 
#mean <.5 max_to_mean is dominats if >.5 then min_to_max is dominant
hist_dom <- inflow_wide %>% group_by(min_fips,max_fips) %>% summarize(percent = mean(n1_min_to_max>n1_max_to_min), .groups='drop')%>% mutate(
  dom = case_when(
    (percent>.5) ~ min_fips,
    (percent <.5) ~ max_fips,
    (percent == .5) ~ "tie" #never true for my dataset but just in case
  )) 
hist_table <- hist_dom %>% count(percent, name = "n_pairs") %>% arrange(percent)

#lets join the two tables based on min_fips, max_fips combinations 
inflow_wide <-inflow_wide %>%
  left_join(
    hist_dom %>% select(min_fips,max_fips,hist_dom_fips=dom),
    by = c("min_fips","max_fips")
  )

#relevant!
#calculate net and pick which flow is dominant
net_n1 <- inflow_wide %>% transmute(
  year_code,
  netsender_code = case_when(
    tie_break_needed ~hist_dom_fips, #this includes both_suppressed and where n1_max_to_min == n1_min_to_max 
    (one_suppressed & suppressed_max_to_min) ~ min_fips,
    (one_suppressed & suppressed_min_to_max) ~ max_fips,
    !(suppressed_min_to_max | suppressed_max_to_min) ~ ifelse(n1_max_to_min > n1_min_to_max, max_fips, min_fips), #tiebreaks handles in tie_break_needed
    TRUE ~ NA_character_ #last fallback case in case my logic did not cover all cases, needs to be same type 
    ),
  netreceiver_code = case_when(
    tie_break_needed ~ifelse(hist_dom_fips==min_fips,max_fips,min_fips), #this includes both_suppressed and where n1_max_to_min == n1_min_to_max 
    (one_suppressed & suppressed_max_to_min) ~ max_fips,
    (one_suppressed & suppressed_min_to_max) ~ min_fips,
    !(suppressed_min_to_max | suppressed_max_to_min) ~ ifelse(n1_max_to_min > n1_min_to_max, min_fips, max_fips), #tiebreaks handles in tie_break_needed
    TRUE ~ NA_character_ #last fallback case in case my logic did not cover all cases 
  ),
  n1_net = case_when(
    tie_break_needed ~ 0, #tie_break_needed == n1_max_to_mean = to n1_min_to_max -> n1_net==0, also both_suppressed -> n1_net == 0
    (one_suppressed & suppressed_max_to_min) ~ n1_min_to_max,#use un supressed n1 as n1_net
    (one_suppressed & suppressed_min_to_max) ~ n1_max_to_min,
    !(suppressed_min_to_max | suppressed_max_to_min) ~ ifelse(n1_max_to_min > n1_min_to_max, n1_max_to_min - n1_min_to_max, n1_min_to_max -n1_max_to_min), #tiebreaks handles in tie_break_needed
    TRUE ~ NA_real_ #last fallback case in case my logic did not cover all cases 
  )
) 

#save new tables
write_csv(net_n1, "data/processed/netflow_n1.csv") #table from which household net graph will be made
write_csv(inflow_wide, "data/processed/pairwise_flows.csv") #table will all the extra variable in case of future analysis needed
#there is also a tiebreak lookup table on dominant states but i'll leave it here for now
