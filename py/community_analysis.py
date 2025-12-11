# -*- coding: utf-8 -*-
"""
Created on Tue Dec  2 12:42:38 2025

@author: mmari13
"""
# $$ import 
import pickle

import igraph as ig
import pandas as pd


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


# %% get communities helper
#retrieve {comunity id: [state_names list]} #maybe not needed i moved everythin into df instead
def get_communties(year, results_dict):
    year_data = results_dict[year] 
    comms = year_data["communities"]
        
    return{cid: comms[cid]["state_names"]for cid in comms}

# %% test that
#rb_1718 = get_communties(1718, rb_results) #works

# %% community to df  
def communities_to_df(results_dict):
    rows = []

    for year, data in results_dict.items():
        comms = data["communities"]
        for cid, comm_data in comms.items():

            for i, state in enumerate(comm_data["state_names"]):
                rows.append({
                    "year": year,
                    "community_id": cid,
                    "state": state,
                    "node_id": comm_data["node_ids"][i]
                })

    return pd.DataFrame(rows)

# %% test that
rb_df = communities_to_df(rb_results)

infomap_df = communities_to_df(infomap_results)


# %% test community flows
def compute_flows_for_year(g, communities_df, year):
    """
    g = graph for that year
    communities_df = big df with year, state, community_id
    year = current year code like 1718
    """
    
    # Filter df for this year only
    cdf = communities_df[communities_df["year"] == year]

    # initialize output table
    flows = []

    # Loop over all edges in that year's graph
    for e in g.es:
        src_state = g.vs[e.source]["name"]
        tgt_state = g.vs[e.target]["name"]
        w = e["weight"]

        # Find community id by year + state name
        c_src = cdf.loc[cdf["state"] == src_state, "community_id"].iloc[0]
        c_tgt = cdf.loc[cdf["state"] == tgt_state, "community_id"].iloc[0]

        flows.append({
            "year": year,
            "src_state": src_state,
            "tgt_state": tgt_state,
            "weight": w, #just the net flow migration between those two states
            "src_comm": c_src,
            "tgt_comm": c_tgt,
            "flow_type": "internal" if c_src == c_tgt else "external"
        })

    return pd.DataFrame(flows)

# %% get flows 
all_flows = []
df = rb_df #or communties_to_df(rb_results) 
#df = infomap_df
for year in years:
    g = year_graphs[year]
    df_year = compute_flows_for_year(g, df, year)
    all_flows.append(df_year)
    
flows_df = pd.concat(all_flows, ignore_index = True)
    
# %% internal/external flow for each community grouped by year


#only one way to be internal, two ways to be external, coming in or going out
#total migration flow inside community
#if large then people tend to move within the region
#region functions as a tight system
internal_totals = flows_df[flows_df["flow_type"] == "internal"].groupby(["year", "src_comm"])["weight"].sum()

#total migratio flow going out of the community, 
#how much population community loses to other regions
external_out = flows_df[flows_df["flow_type"] == "external"].groupby(["year", "src_comm"])["weight"].sum()

#total migration flow coming into community
#how much population community gains from other regions 
external_in = flows_df[flows_df["flow_type"] == "external"].groupby(["year", "tgt_comm"])["weight"].sum()



# %% lets make table out of those 
#internal totals
internal = (
    flows_df[flows_df["flow_type"] == "internal"]
        .groupby(["year", "src_comm"])["weight"]
        .sum()
        .reset_index()
        .rename(columns={"src_comm": "community_id", "weight": "internal_total"})
)

external_out = (
    flows_df[flows_df["flow_type"] == "external"]
        .groupby(["year", "src_comm"])["weight"]
        .sum()
        .reset_index()
        .rename(columns={"src_comm": "community_id", "weight": "external_out"})
)

external_in = (
    flows_df[flows_df["flow_type"] == "external"]
        .groupby(["year", "tgt_comm"])["weight"]
        .sum()
        .reset_index()
        .rename(columns={"tgt_comm": "community_id", "weight": "external_in"})
)


# %% merge them
#first we groups seperately now extract just the columns
#and merge community ids
flows_by_comm = (
    internal
        .merge(external_out, on=["year", "community_id"], how="outer")
        .merge(external_in, on=["year", "community_id"], how="outer")
)

## not need for this data set but its possilbe a community could have no
## internal or external flows so we would need to fill that
#migration balance
flows_by_comm = flows_by_comm.fillna(0)

# %% compute net external
#if negative, region is net lose, if positive region is net winner
flows_by_comm["net_external"] = (
    flows_by_comm["external_in"] - flows_by_comm["external_out"]
)


# %% make growing, shrinking, or stable classification
#i want a column for "winner/loser"
#maybe better labeling as growing, shrinking or stable 


#making it have a threshold near zero to account for communities that have
#non 0 inflow/outflow but its 'negligible' relative to its total migration activity
#we're not labeling states as population losers or winner because our dataset
#doesn't have total population data
def classify_flow(row):
    total_flow = row["internal_total"] + row["external_out"] + row["external_in"]

    if total_flow == 0:
        return "Stable"  # avoids divide by zero

    ratio = abs(row["net_external"]) / total_flow

    if ratio < 0.05:
        return "Stable"
    elif row["net_external"] > 0:
        return "Attractor"
    else:
        return "Disperser"



# %% make the classification column
# apply row-wise
flows_by_comm["flow_profile"] = flows_by_comm.apply(classify_flow, axis=1)


# %% I want to identy fy who are the internal hubs and senders in each state
# %% i know there is somethign wrong here but i just can't figure it out

#get states(edges) that are maked internal 
#internal_flows = flows_df[flows_df["flow_type"] == "internal"]

#group table by target state
#migration arriving from another state in the same community
internal_in = (
    flows_df[flows_df["flow_type"] == "internal"]
      .groupby(["year", "tgt_state"])["weight"]
      .sum()
      .reset_index()
      .rename(columns={"tgt_state": "state", "weight": "internal_in"})
)

#group table by source state
#migration leaving state going to another state in same commuity
internal_out = (
    flows_df[flows_df["flow_type"] == "internal"]
      .groupby(["year", "src_state"])["weight"]
      .sum()
      .reset_index()
      .rename(columns={"src_state": "state", "weight": "internal_out"})
)
#merge
#bystate_internal = (
#    pd.merge(internal_in, internal_out,
#             on=["year", "state"],
#             how="outer")
#      .fillna(0)
#)

# %% extrenal flows
#migration arriving to a state from a different community
external_in = (
    flows_df[flows_df["flow_type"] == "external"]
      .groupby(["year", "tgt_state"])["weight"]
      .sum()
      .reset_index()
      .rename(columns={"tgt_state": "state", "weight": "external_in"})
)


# external OUT: from this state to another community
#migration leaving state to a state in a different community
external_out = (
    flows_df[flows_df["flow_type"] == "external"]
      .groupby(["year", "src_state"])["weight"]
      .sum()
      .reset_index()
      .rename(columns={"src_state": "state", "weight": "external_out"})
)

# %% merge internal and external flows for each state



flows_by_state = (
    internal_in
      .merge(internal_out, on=["year", "state"], how="outer")
      .merge(external_in, on=["year", "state"], how="outer")
      .merge(external_out, on=["year", "state"], how="outer")
      
)

# %% missing 
#fill missing
flows_by_state = flows_by_state.fillna(0)



# %% merge in community id
#merge needs data df to look up ids
df = rb_df #or communities_to_df(rb_results)
state_comm = df[["year", "state", "community_id"]]

flows_by_state= (
    flows_by_state
      .merge(state_comm, on=["year", "state"], how="left")
)



# %%
focus_states = ["California", "Florida", "New York", "Texas", "Illinois", "Ohio"]

focus_table = flows_by_state[
    flows_by_state["state"].isin(focus_states)
].sort_values(["state", "year"])

#net internal = state pull migration from outside its community
#positive -> state is gaining people from inside its own community
#negative -> state is losing peopel to other states inside its community
focus_table["net_internal"] = focus_table["internal_in"] - focus_table["internal_out"]

#net external: positive-> state pulls migrant from outside its region,
#               negative -> state loses migratnt to other regions
focus_table["net_external"] = focus_table["external_in"] - focus_table["external_out"]


focus_table[
    ["year", "state", "community_id",
     "internal_in", "internal_out",
     "external_in", "external_out",
     "net_internal", "net_external"]
]


#comunity migration bias index
#CMB = net_external-net_internal
focus_table['RPB'] = focus_table["net_external"] + focus_table["net_internal"]

# %%
focus_2 = focus_table[["year", "state", "net_internal", "net_external"]].copy()

# %%
net_internal_table = (
    focus_2
        .pivot(index="year", columns="state", values="net_internal")
        .reset_index()
        .sort_values("year")
)

net_internal_table

net_external_table = (
    focus_2
        .pivot(index="year", columns="state", values="net_external")
        .reset_index()
        .sort_values("year")
)

net_external_table

# %%
focus_3 = focus_table[["year", "state", "net_internal", "net_external", "RPB", "community_id"]].copy()


rpb_table = (
    focus_3
        .pivot(index="year", columns="state", values="RPB")
        .reset_index()
        .sort_values("year")
)

rpb_table
# %% idk where but im missing data in internal_in and i don't know how to fix it
# %% compute degree or strenth cenrality within each community
# %% find bridge states
