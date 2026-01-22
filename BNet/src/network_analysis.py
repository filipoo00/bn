import random

import networkx as nx
from pyboolnet.file_exchange import bnet2primes
from pyboolnet.state_transition_graphs import primes2stg

def convert_network_to_bnet(network):
    lines = []
    for node, info in network.items():
        lines.append(f"X{node}, {info['logic']}")

    return "\n".join(lines)

def get_stg_from_network(network, update):
    bnet_str = convert_network_to_bnet(network)
    primes = bnet2primes(bnet_str)
    stg = primes2stg(primes, update)
    return stg

def get_attractors(stg):
    return list(nx.attracting_components(stg))

def get_attractors_len(attractors):
    return list(len(a) for a in attractors)

def get_all_starting_states_with_longest_paths(basins):
    starting_states = {}

    for aid, basin_paths in basins.items():
        max_len = max(p["transient_length"] for p in basin_paths)

        starting_states[aid] = [
            p["path"][0]
            for p in basin_paths
            if p["transient_length"] == max_len
        ]

    return starting_states

def get_max_transient_len_per_attractor(basins):
    return {
        aid: max(p["transient_length"] for p in basin_paths)
        for aid, basin_paths in basins.items()
    }

def stg_statistics(basins, attractors):
    stats = {
        "num_of_attractors": len(attractors),
        "attractor_sizes": get_attractors_len(attractors),

        "max_transient_len_per_attractor":
            get_max_transient_len_per_attractor(basins),

        "longest_path_states_start":
            get_all_starting_states_with_longest_paths(basins),

        "representative_attractor_state": {
            i: next(iter(attr)) for i, attr in enumerate(attractors)
        }

    }

    return stats

def trajectory_to_attractor(stg, start_state, attractor_sets, mode="sync"):
    visited = []
    state = start_state

    while True:
        visited.append(state)

        for attr_id, attr in enumerate(attractor_sets):
            if state in attr:
                return {
                    "path": visited,
                    "attractor_id": attr_id,
                    "transient_length": len(visited) - 1
                }

        successors = list(stg.successors(state))
        if not successors:
            raise RuntimeError("Dead end")

        if mode == "async":
            state = random.choice(successors)
        else:
            state = successors[0]

def analyze_entire_state_space(stg, attractor_sets, mode):
    basins = {i: [] for i in range(len(attractor_sets))}
    
    for state in stg.nodes():
        res = trajectory_to_attractor(stg, state, attractor_sets, mode)
        aid = res["attractor_id"]
        basins[aid].append(res)
        
    return basins