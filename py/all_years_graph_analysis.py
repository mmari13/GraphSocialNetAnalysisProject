# -*- coding: utf-8 -*-
"""
Created on Mon Dec  1 19:32:19 2025

@author: Marianna Matousek
"""

# %% import
from igraph import Graph
g = Graph.Read_Pickle("net_graph.pkl") #pickled in load_netmigratin_graph.py

# %% 
#check that it worked
print("Vertices:" ,g.vcount())
print("Edges:", g.ecount())
print(g.summary())

# %% Exploratory analysis of all years of data
# Biggest senders, calculated using weighte out degree and sorted 
out_strength = g.strength(mode="out", weights = g.es["weight"])

#combine with node names
senders = [(g.vs[i]["name"], out_strength[i]) for i in range(g.vcount())]

#sort by descending
senders_sorted = sorted(senders, key = lambda x: x[1], reverse = True)

print("top 10 senders:")
for name, val in senders_sorted[:10]:
  print(f"{name}: {val}")
  
# INTERPRETATION: "California experiences the highest total net outflow of households across all its outgoing edges, across the 2017-2022 period"

print("\n")

# Biggest receivers, calculated using weighted in degree and sorted
in_strength = g.strength(mode="in", weights=g.es["weight"])

receivers = [(g.vs[i]["name"], in_strength[i]) for i in range(g.vcount())]
receivers_sorted = sorted(receivers, key=lambda x: x[1], reverse=True)

print("Top 10 receivers:")
for name, val in receivers_sorted[:10]:
    print(f"{name}: {val}")
    
# INTERPRETATION: "Florida is receiving the most household migration from other states in this data set. More specifically, Florida has had the most household migration over the 2017-2022 period."

# %% Unweighted degree - measuring the number of connections
# Out-degree (number of edges going out)
out_deg = g.outdegree()
print("Top 10 nodes by number of outgoing edges:")
for i in sorted(range(g.vcount()), key=lambda x: out_deg[x], reverse=True)[:10]:
    print(g.vs[i]["name"], out_deg[i])
    
print("\n")

# In-degree (number of edges coming in)
in_deg = g.indegree()
print("Top 10 nodes by number of incoming edges:")
for i in sorted(range(g.vcount()), key=lambda x: in_deg[x], reverse=True)[:10]:
    print(g.vs[i]["name"], in_deg[i])
    
    
# %% ALL degree just shows all states as having 250 for all 