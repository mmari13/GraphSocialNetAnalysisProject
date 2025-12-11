# -*- coding: utf-8 -*-
"""
Created on Mon Dec  1 19:56:29 2025

@author: Marianna Matousek
"""
#splitting the all years graph and all years edge data into mutliple graphs
# and multiple years
#running leiden
#running infomap

# %% Import
from igraph import Graph
import pandas as pd
import leidenalg
from infomap import Infomap
import pickle 


# %%
#load all year graph and edgelist dataframe

g = Graph.Read_Pickle("net_graph.pkl") #pickled in load_netmigration_graph.py
df = pd.read_pickle("edgelist_withstatenames.pkl")


# %% Build seperate graphs for each year
years = [1718, 1819, 1920, 2021, 2122]
year_graphs = {}
year_df = {}

for year in years:
  #filter original df by year code
  df_year = df[(df['year_code'] == year)]
  
  #store the df
  year_df[year] = df_year
    
  # Make an edge list and create graph from it using TupleList to infer the nodes
  edges = list(zip(df_year['sender_name'], df_year['receiver_name']))
  g = Graph.TupleList(edges, directed=True)
  
  #assign weights
  g.es['weight'] = df_year['n1_net'].tolist()
  
  #store the graph
  year_graphs[year] = g

# %% Run Leiden
years = [1718, 1819, 1920, 2021, 2122]
all_results = {}

# %% Modularity leiden 
for year,g in year_graphs.items():
  # Run Leiden community detection
    partition = leidenalg.find_partition(g,leidenalg.ModularityVertexPartition, weights=g.es['weight'], seed=112625)
    all_results[("modularity","default", year)] = partition
    
# %% CMP leiden
cmp_parameters = [1.0, 2.0, 5.0, 10.0, 20.0, 30.0] #resolution parameters

for p in cmp_parameters:
    for year,g in year_graphs.items():
      # Run Leiden community detection
        partition = leidenalg.find_partition(g,leidenalg.CPMVertexPartition,resolution_parameter = p,  weights=g.es['weight'], seed=112625)
        all_results[("CPM", p , year)] = partition

# %% RB leiden
rb_parameters = [.4,.5,.6,.7,.8,.9, 1.0, 1.5, 1.7, 2.0]
for p in rb_parameters:
    for year,g in year_graphs.items():
      # Run Leiden community detection
        partition = leidenalg.find_partition(g,leidenalg.RBConfigurationVertexPartition,resolution_parameter = p,  weights=g.es['weight'], seed=112625)
        all_results[("RB", p , year)] = partition



# %% Look at the results

#Modularity results
for year in years:
    g = year_graphs[year] #get the graph for the year
    part= all_results[("modularity","default", year)] # get the modularity resualt for the year
    
    print(f"==== {year} ===")
    print("Modularity score:", part.q)
    
    for i, comm in enumerate(part):     # iterate over communities
        state_names = [g.vs[idx]["name"] for idx in comm]
        print(f"  Community {i}: {state_names}")
        
    print()
    
# %%


for year in years:
    part = all_results[("modularity", "default", year)]
    #each year is a partition and each partition gets a score
    print(f" {year} Modularity score: {part.q}") 
    
#INTERPRETATION, negative modularity scores probably mean the clusters found 
#are worse than random chance/ maybe not maybe it being directed changes things
# %%
#lets skip the communites and look at the scores
# RB has 'rb energy'

for p in rb_parameters:
    for year in years:
        part = all_results[("RB", p, year)] 
        print(f"{year} RB(p={p}) score: {part.q}")
        
    print("\n")
    
#INTERPRETATION: here for RB energy its okay to be negative but its identical to modularity for y = 1.0

# %% Look at the results of RB communties

#RB leiden results
p = 1.5 #pick parameter 
for year in years:
    g = year_graphs[year] #get the graph for the year
    # get the rb results for that year and parameter
    part= all_results[("RB", p , year)] 
    
    print(f"==== {year} ===")
    print("RB score:", part.q)
    
    for i, comm in enumerate(part):     # iterate over communities
        state_names = [g.vs[idx]["name"] for idx in comm]
        print(f"  Community {i}: {state_names}")
        
    print()
    

# %%
#lets skip the communites and look at the scores
# CPM has 'rb energy'

for p in cmp_parameters:
    for year in years:
        part = all_results[("CPM", p, year)] 
        print(f"{year} CPM(p={p}) score: {part.q}")
        
    print("\n")
    
#INTERPRETATION: CPM found no communities accept at extreme resolution 
#parameters and even those were just singleton states being cut out
#CPM produces zero or near zero quality values across all years and parameters 


# %% Trying infomap
#Infomap results are a list of nodes with node id and community id
# not a VertexPartition object like Leiden
#will need to group nodes by module id
#no q score, results interpreted qualitatively

infomap_results = {}
for year in years:
    print(f"/nRunning infomap on {year}...")
    
    g = year_graphs[year] #get the graph
    im = Infomap("--directed --two-level") #directed flow clustering
    
    #Add each edge to infomap bc infomap is not tied to igraph internally
    for e in g.es:
        im.add_link(e.source,e.target, e["weight"])
        
    im.run()

    #  group nodes by their community id 
    #i wan tto keep both names and id for graphing purposes later
    communities = {}
    for node in im.nodes:
       cid = node.module_id
       vid = node.node_id
       state_name = g.vs[vid]["name"]
       
       #if community exists apend else add community
       if cid not in communities: 
           communities[cid] = {"node_ids":[], "state_names":[]}
           
       communities[cid]["node_ids"].append(vid)
       communities[cid]["state_names"].append(state_name) 
       
    #save to resutl dictionary
    infomap_results[year] = {"year": year, "algorithm": "infomap", 
                             "p": "none", "communities": communities}
    

#%% Extracting data from VertexPartition objects
#so its in the same format as infomap data but also so it can be pickled if needed

#extracting rb data
p = .7 #pick a parameter 
rb_p7_results = {} 

for year in years:
    g= year_graphs[year]
    part = all_results[("RB", p,year)] #retrieve VertexPartition obj
    
    communities= {}
    for cid, comm in enumerate(part):
        node_ids = list(comm)
        state_names = [g.vs[idx]["name"] for idx in comm] 
        
        communities[cid] = {
            "node_ids": node_ids,
            "state_names": state_names
            }
        
    rb_p7_results[year] = {"year": year, "algorithm": "RB", "p": p, 
                           "communities": communities}

# extracting modularity data
p = 'none' #do none like for infomap
modularity_results = {} 

for year in years:
    g= year_graphs[year]
    part = all_results[("modularity", 'default', year)] #retrieve VertexPartition obj
    
    communities= {}
    for cid, comm in enumerate(part):
        node_ids = list(comm)
        state_names = [g.vs[idx]["name"] for idx in comm] 
        
        communities[cid] = {
            "node_ids": node_ids,
            "state_names": state_names
            }
        
    modularity_results[year] = {"year": year, "algorithm": "modularity", "p": p, 
                           "communities": communities}


# %% general print loop for  === year===, community_id: [state_names]
# for both infomap and leiden results in this format
#infomap_results[year] = {
#    "year": year,
#    "algorithm": "infomap",
#    "p": "none",
#    "communities": {
#        cid: {
#            "node_ids": [...],
#            "state_names": [...]
#        }
#    }
#}
results = infomap_results #or do infomap_results
for year in years:
    print(f"\n===={year}====")
    g = year_graphs[year]
    comms = results[year]["communities"]

    for cid, nodes in comms.items():
        #state_list = [g.vs[idx]["name"] for idx in nodes]
        print(f"  Community {cid}: {nodes['state_names']}")
        
# %% save graphs so i can use them later
for year, g in year_graphs.items():
    g.write_pickle(f"graph_{year}.pkl")
        
# %% save the results so i can do visualization/deeper analysis in another document
all_results = {
    "rb_p7": rb_p7_results,
    "infomap": infomap_results,
    "modularity": modularity_results
    }

with open("comm_results_all.pkl", "wb") as f:
    pickle.dump(all_results, f)