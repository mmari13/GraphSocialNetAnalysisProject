# -*- coding: utf-8 -*-
"""
Created on Wed Dec  3 02:57:43 2025

@author: mmari13
"""

# $$ import 
import pickle
import igraph as ig
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors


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
    

    

# %% getting map of america
# path to shapefile 
shapefile_path = r"C:\Users\12343\OneDrive\Documents\Fall 2025\Graph and Social Net Analysis 2025\USMigrationNetworkAnalysisProject_Fall2025\data\map data\ne_110m_admin_1_states_provinces.shp"
us_states = gpd.read_file(shapefile_path)

# filter to usa 
us_states = us_states[us_states['admin'] == 'United States of America']

# %%
# to_crs() converts geometry coordinate values from geographic crs to projected crs
#so its possible to complute centroids and draw edges
#NAD83 conus albers equal area projection
#ensures areas on map are proportional to real world states 
us_states = us_states.to_crs(epsg=5070) 

# %%
#adding columns to us_states shapefile
#
us_states["cx"] = us_states["geometry"].centroid.x #x coord for centroid
us_states["cy"] = us_states["geometry"].centroid.y #y coord for centroid


# %% helper: map each state to its community for a given year
def get_state_to_comm(rb_results, year):
    comms = rb_results[year]["communities"]
    mapping = {}

    for cid, info in comms.items():
        for s in info["state_names"]:

            # fix so washington dc names
            if s == "District Of Columbia":
                s = "District of Columbia"

            mapping[s] = cid

    return mapping

# %% helper: return dc to original name
def norm_state(s): 
    if s == "District Of Columbia":
        return "District of Columbia"
    return s

# %% visualize flows touching a selected state

#pick year and stat
year=2122
state="California"

#retrieve all states in community
state_to_comm = get_state_to_comm(rb_results, year)
state_comm = state_to_comm[state] #get the community for state
community_states = [s for s, cid in state_to_comm.items() if cid == state_comm] #collect all states in that community


# get list of (source_state, target_state) for every edge 
g = year_graphs[year]
edges_full = [(norm_state(g.vs[e.source]["name"]), norm_state(g.vs[e.target]["name"])) for e in g.es] #without norm_state get a key error

#get list of edges
weights_full = g.es["weight"] 

#zip edges and weights
edges_with_weights = zip(edges_full, weights_full)

#to see inside zip do
#list(zip(edges_with_weights))


# edges that touch the selected state
touching_edges = []
touching_weights = []
for (s, t), w in edges_with_weights:
    if s == state or t == state:
        touching_edges.append((s, t))
        touching_weights.append(w)

# intra-community vs inter-community
intra_edges = []
intra_weights = []
inter_edges = []
inter_weights = []

for (s, t), w in zip(touching_edges, touching_weights):
    if s in community_states and t in community_states:
        intra_edges.append((s, t))
        intra_weights.append(w)
    else:
        inter_edges.append((s, t))
        inter_weights.append(w)

# set colors
cmap = plt.colormaps["tab10"] #same as community_visualization but i don't know if it worked
community_color = cmap(state_comm)
community_hex = mcolors.to_hex(community_color)

# plot map
fig, ax = plt.subplots(1, 1, figsize=(12, 8)) #size in inches

# color by community
us_states.plot(
    ax=ax,
    color=[community_hex if s in community_states else "lightgrey"
           for s in us_states["name"]],
    edgecolor="black"
)

# highlight selected state
us_states[us_states["name"] == state].plot(
    ax=ax, color="gold", edgecolor="black", linewidth=2
)

# coordinate lookup
#maps state name to (x,y) centroid coordianates 
coords = {row["name"]: (row["cx"], row["cy"]) for i , row in us_states.iterrows()}

# draw intra community edges
for (s, t), w in zip(intra_edges, intra_weights):
    ax.plot(
        [coords[s][0], coords[t][0]], #x coord for sourse state, x coord for target state 
        [coords[s][1], coords[t][1]], # y coord for source and target states
        color="lightyellow", #change to light blue or light yellow as necessary
        alpha=0.7,
        
        #max() returns whichever is larger, so at min the line would be .8
        #depending on weight of migration the line gets thicker
        linewidth=max(w / 5000, 0.8) 
        
    )

# draw inter community edges
for (s, t), w in zip(inter_edges, inter_weights):
    ax.plot(
        [coords[s][0], coords[t][0]], #retrieve coordinates
        [coords[s][1], coords[t][1]],
        color="darkred",
        linestyle="--", #dashed lines
        alpha=0.6,
        linewidth=max(w / 5000, 0.8)
    )

# draw node for selected state
cx, cy = coords[state]
ax.scatter(cx, cy, color="black", s=60, zorder=5)

ax.set_title(
    f"Flows Touching {state} in {year}\n"
    f"(White = Intra-community, Red dashed = Cross-community)",
    fontsize=14
)

ax.axis("off") 

# Save plot
filename = f"overlay_{state}_{year}.png"
fig.savefig(filename, dpi=300, bbox_inches="tight")
print("Saved:", filename)

plt.show()







