# -*- coding: utf-8 -*-
"""
Created on Mon Dec  1 18:07:20 2025

@author: Marianna Matousek
"""

# %% Import
from igraph import Graph 
import igraph as ig 
import pandas as pd
import duckdb
import leidenalg
import pickle
import geopandas as gpd
import matplotlib.cm as cm
import matplotlib.colors as mcolors

# %% Connect to DB
#connect to duckdb
con = duckdb.connect(r"C:\Users\12343\OneDrive\Documents\Fall 2025\Graph and Social Net Analysis 2025\USMigrationNetworkAnalysisProject_Fall2025\db\migration.duckdb")


# %% 
#load household net flow to df
household_netflow = con.execute("SELECT * FROM household_netflow").df() #netflow table
print(household_netflow.head())
print(household_netflow.columns)


#load state lookup table to df
state_lookup = con.execute("SELECT * FROM state_lookup").df()
print(state_lookup.head())


# %% Merge tables
#query to merge table so state names can be used instead of statfips
query = """
SELECT 
  h.year_code,
  h.netsender_code,
  s1.state_name AS sender_name,
  h.netreceiver_code,
  s2.state_name AS receiver_name,
  h.n1_net
FROM household_netflow h
LEFT JOIN state_lookup s1
  ON h.netsender_code = s1.statefips
LEFT JOIN state_lookup s2
  ON h.netreceiver_code = s2.statefips
"""

df = con.execute(query).df()
# %%
print(df.head()) #quick check that merge happened

# %% Make edglist for igraph
# just making a (sender_name, receiver_name) pairs list and a list for n1_net 
#they have the same index so that will be used when initiating graph 
edges = list(zip(df["sender_name"], df["receiver_name"])) #combines netsender and netreceiver code into pairs
weights = df["n1_net"].tolist()

# %% Loading to igraph
g = Graph.TupleList(edges, directed=True, weights = weights ) 
#above did not set weight for some reason so need to do it manually
g.es["weight"] = df["n1_net"].tolist() #this worked

#checking it worked
print("Vertices:" ,g.vcount())
print("Edges:", g.ecount())
print(g.summary())

# %%
g.write_pickle("net_graph.pkl")

# %% 
df.to_pickle("edgelist_withstatenames.pkl")

# %% Disconnect form DB 

con.close()
