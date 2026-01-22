import os
import re
import networkx as nx
import matplotlib.pyplot as plt
from networkx.drawing.nx_agraph import graphviz_layout

def plot_and_save_stg(stg: nx.DiGraph, output_path, filename, attractor_sets=None):
    plt.figure(figsize=(20, 10))
    pos = graphviz_layout(stg, prog="dot", args="-Grankdir=TB")

    node_colors = {}
    for n in stg.nodes():
        node_colors[n] = "white"
    
    if attractor_sets:
        cmap = plt.get_cmap('tab10') 
        for i, attr_set in enumerate(attractor_sets):
            color = cmap(i % 10)
            for node in attr_set:
                node_colors[node] = color

    colors_list = [node_colors[n] for n in stg.nodes()]
    
    nx.draw_networkx_nodes(
        stg, pos,
        node_color=colors_list,
        node_size=2000,
        edgecolors="black",
        linewidths=1.5
    )
    nx.draw_networkx_labels(stg, pos, font_size=8)

    for u, v in stg.edges():

        nx.draw_networkx_edges(
            stg, pos,
            edgelist=[(u, v)],
            arrows=True,
            arrowstyle='-|>',
            arrowsize=15,
            width=1.0,
            edge_color="black",
            min_source_margin=22,
            min_target_margin=22,
        )

    os.makedirs(output_path, exist_ok=True)
    plt.savefig(os.path.join(output_path, f"{filename}.png"),
                dpi=300, bbox_inches="tight")
    plt.close()


def save_network_full(network, output_base_dir, network_id):
    dir = os.path.join(output_base_dir, f"network_{network_id}")
    os.makedirs(dir, exist_ok=True)

    network_file = os.path.join(dir, "network.txt")
    with open(network_file, "w") as f:
        for node, info in network.items():
            parents_str = ",".join([f"X{p}" for p in info['parents']])
            f.write(f"X{node}\t{parents_str}\n")

    logic_file = os.path.join(dir, "logic.txt")
    with open(logic_file, "w") as f:
        for node, info in network.items():
            f.write(f"X{node}: {info['logic']}\n")


def generate_files_with_trajectories(datasets, num_nodes, output_base_dir, network_id):
    dir = os.path.join(output_base_dir, f"network_{network_id}")
    os.makedirs(dir, exist_ok=True)

    for ds_name, trajectories in datasets.items():

        filename = os.path.join(dir, f"dataset_{ds_name}.bnf")

        with open(filename, 'w') as f:
            f.write("#default 0 1\n") 
            
            exp_spec = ["EXPERIMENTS"]
            for t_idx, path in enumerate(trajectories):
                for s_idx in range(len(path)):
                    exp_spec.append(f"T{t_idx}:{s_idx}")
            
            f.write(" ".join(exp_spec) + "\n")
            
            for i in range(num_nodes):
                row_values = []
                for path in trajectories:
                    for state_str in path:
                        row_values.append(state_str[i])
                
                line = f"X{i}\t" + "\t".join(row_values)
                f.write(line + "\n")


def load_sif(path):
    G = nx.DiGraph()
    with open(path) as f:
        for line in f:
            src, _, dst = line.strip().split()
            G.add_edge(src, dst)
    return G


def load_ground_truth(path):
    G = nx.DiGraph()
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            node, parents_str = line.split("\t")
            parents = parents_str.split(",") if parents_str else []
            for p in parents:
                G.add_edge(p, node)
    return G

def convert_model_to_dict(model_file):
    logic_dict = {}
    parents_dict = {}

    with open(model_file) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            if ":" in line:
                target, logic = line.split(":", 1)
                target = target.strip().lstrip("$")
                logic = logic.strip()
                logic_dict[target] = logic
                continue

            if "->" in line:
                src, tgt = line.split("->")
                src = src.strip().lstrip("$")
                tgt = tgt.strip()
                parents_dict.setdefault(tgt, []).append(src)
            elif "-|" in line:
                src, tgt = line.split("-|")
                src = src.strip().lstrip("$")
                tgt = tgt.strip()
                parents_dict.setdefault(tgt, []).append(src)

    all_nodes = list(sorted(set(list(parents_dict.keys()) + list(logic_dict.keys()))))
    node_to_idx = {name: i for i, name in enumerate(all_nodes)}
    idx_to_X = {i: f"X{i}" for i in range(len(all_nodes))}

    network = {}
    for node in all_nodes:
        idx = node_to_idx[node]
        parents_idx = [node_to_idx[p] for p in parents_dict.get(node, [])]

        logic = logic_dict.get(node, None)
        if logic:
            for orig_name, p_idx in node_to_idx.items():
                logic = re.sub(rf"\b{re.escape(orig_name)}\b", f"X{p_idx}", logic)

        network[idx] = {
            "parents": parents_idx,
            "truth_table": None, 
            "logic": logic
        }

    return network