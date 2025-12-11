# R/00_setup.R
# -----------------
# List of required packages
required_packages <- c(
  "dplyr",     # data manipulation
  "arrow",     # read/write Parquet
  "DBI",       # database interface
  "duckdb",    # embedded database
  "readr",     # read CSV/text
  "ggplot2",   # visualization (optional)
  "tidyr"      # data tidying / reshaping
)

# Install any missing packages
installed_packages <- rownames(installed.packages()) #extracts just package names into a character vector from the matrix of all installed packages given by installed.packages()
for (pkg in required_packages) {
  if (!(pkg %in% installed_packages)) { #%in% checks if each element in left hand side is in rhs vector
    install.packages(pkg, dependencies = TRUE) #makes sure dependencies also installed
  }
}

# Load all packages
invisible(lapply(required_packages, library, character.only = TRUE))       
#basically doing library("dplyr") but we're extracting package names from a 
#character vector so we need to do character.only = TRUE 
#lapply aplies a function to each element of a list or vector so we're callign 
#library on each element of required_packages but because its a character vector 
#we need characer.ony to treat it like a package name, the symbol dplyr not strin "dplyr"
#invisible() hides the printed output from lapply and library calls 

# Optional: global options
options( #options() sets global prefeces that apply until you close R session
  #dplyr.summarise.inform = FALSE, #fixes a summarize feature but i like it so I'll leave it
)

message("✅ All required R packages loaded successfully.")


