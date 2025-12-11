# -*- coding: utf-8 -*-
"""
Created on Wed Dec 10 04:19:01 2025

@author: mmari13
"""

# $$ import 
import pickle

import igraph as ig
import pandas as pd
from collections import Counter

# $$ retrieve pickles
#community data
all_results = pickle.load(open("comm_results_all.pkl", "rb")) #pickled in run_comm_detection.py

rb_results = all_results["rb_p7"]

infomap_results = all_results["infomap"]

#graph data putting it back into dict
years = [1718, 1819, 1920, 2021, 2122]
year_graphs = {}
for year in years:
    year_graphs[year] = ig.Graph.Read_Pickle(f"graph_{year}.pkl")

# %% total migration volume per year
for year in years:
    g_year = year_graphs[year]
    total_flow = sum(g_year.es["weight"])
    print(year, total_flow)
    
    
# %% top sender and receiver per year not just all years combined
for year, g in year_graphs.items():
    out_strength = g.strength(mode="out", weights=g.es["weight"])
    in_strength = g.strength(mode="in", weights=g.es["weight"])
    
    print(f"{year}:")
    print("Top sender:", g.vs[out_strength.index(max(out_strength))]["name"], max(out_strength))
    print("Top receiver:", g.vs[in_strength.index(max(in_strength))]["name"], max(in_strength))

# %% persistant sender-receiver pairs