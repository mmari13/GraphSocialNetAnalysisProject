# -*- coding: utf-8 -*-
"""
Created on Wed Dec  3 01:58:31 2025

@author: mmari13
"""

# $$ import 
import pickle
from pathlib import Path
import igraph as ig
import pandas as pd

import geopandas as gpd
import matplotlib.pyplot as plt

#trying to set up indirect paths retroactively don't know how successful
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent

# $$ retrieve pickles
#community data
all_results = pickle.load(open(SCRIPT_DIR / "comm_results_all.pkl", "rb")) #pickled in run_comm_detection.py

rb_results = all_results["rb_p7"]

infomap_results = all_results["infomap"]

#graph data putting it back into dict
years = [1718, 1819, 1920, 2021, 2122]
year_graphs = {}
for year in years:
    year_graphs[year] = ig.Graph.Read_Pickle(SCRIPT_DIR / f"graph_{year}.pkl")
    
    
# %% getting map of america
# path to shapefile 



shapefile_path = PROJECT_ROOT / "data" / "map data" / "ne_110m_admin_1_states_provinces.shp"
us_states = gpd.read_file(shapefile_path)

#shapefile contains all states/provinces/regions 
#filter to united states:
us_states = us_states[us_states['admin'] == 'United States of America'] #admin is the variable for parent coutnry of the state/region

# %% plot the map

def make_comm_df_from_results(results, year):
    comms = results[year]["communities"]
    rows = []

    for cid, info in comms.items():
        # info should contain "state_names"
        for state in info["state_names"]:
            rows.append({"name": state, "community": cid})

    return pd.DataFrame(rows)
 # %% merge with us data file
year = 2122  # or any year you want

#change
#comm_df = make_comm_df_from_results(rb_results, year)
comm_df = make_comm_df_from_results(infomap_results, year)

us_states_plot = us_states.merge(comm_df, on="name", how="left")

# %%plot the community map
fig, ax = plt.subplots(1, 1, figsize=(12, 8))

us_states_plot.plot(
    column='community',
    categorical=True,
    cmap='tab10',      # qualitative colormap
    legend=True,
    edgecolor='black',
    ax=ax
)

#change
#ax.set_title(f"US States by RB(0.7) Community ({year})", fontsize=16)
ax.set_title(f"US States by Infomap Community ({year})", fontsize=16)
ax.axis('off')

ax.axis('off')

plt.show()

#change
#fig.savefig(f"rb_07_map_{year}.png", dpi=300, bbox_inches="tight")
fig.savefig(f"infomap_map_{year}.png", dpi=300, bbox_inches="tight")
