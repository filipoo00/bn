import sys
import os
import random
import numpy as np
import csv

import construct_bn, datasets, network_analysis, metrics, utils

NET_DIR = "../data/networks"
TRAJ_DIR_SYNC = "../data/trajectories/sync"
TRAJ_DIR_ASYNC = "../data/trajectories/async"
RECON_DIR_SYNC = "../../BNfinder/data/reconstructions/sync"
RECON_DIR_ASYNC = "../../BNfinder/data/reconstructions/async"
EVAL_DIR_SYNC = "../data/evaluations/sync"
EVAL_DIR_ASYNC = "../data/evaluations/async"
MODELS_DIR = "../data/models"

def set_seed(seed_value=123):
    random.seed(seed_value)
    np.random.seed(seed_value)

def run_generate_data():
    set_seed(333)
    network_sizes = [5, 8, 10, 12, 16]

    if not os.path.exists(NET_DIR):
        os.makedirs(NET_DIR)

    if not os.path.exists(TRAJ_DIR_SYNC):
        os.makedirs(TRAJ_DIR_SYNC)
    
    if not os.path.exists(TRAJ_DIR_ASYNC):
        os.makedirs(TRAJ_DIR_ASYNC)

    for network_id, num_nodes in enumerate(network_sizes, start=1):
        net = construct_bn.generate_boolean_network(num_nodes, max_parents=3)

        utils.save_network_full(net, NET_DIR, network_id)

        stg_sync = network_analysis.get_stg_from_network(net, "synchronous")
        stg_async = network_analysis.get_stg_from_network(net, "asynchronous")

        attractor_sets_sync = network_analysis.get_attractors(stg_sync)
        basins_sync = network_analysis.analyze_entire_state_space(
            stg_sync, 
            attractor_sets_sync, 
            "synchronous"
        )
        stats_sync = network_analysis.stg_statistics(basins_sync, attractor_sets_sync)

        data_sync = datasets.create_datasets_sync(stg_sync, stats_sync)
        data_async = datasets.create_datasets_async(stg_async)
        utils.generate_files_with_trajectories(data_sync, num_nodes, TRAJ_DIR_SYNC, network_id)
        utils.generate_files_with_trajectories(data_async, num_nodes, TRAJ_DIR_ASYNC, network_id)

def run_evaluate_reconstruction(net_dir, eval_dir, recon_dir):
    os.makedirs(eval_dir, exist_ok=True)

    for network_folder in os.listdir(net_dir):
        net_path = os.path.join(net_dir, network_folder, "network.txt")
        if not os.path.exists(net_path):
            continue

        G_true = utils.load_ground_truth(net_path)
        recon_folder = os.path.join(recon_dir, network_folder)
        if not os.path.exists(recon_folder):
            continue

        results = []

        for sif_file in sorted(os.listdir(recon_folder)):
            if not sif_file.endswith(".sif"):
                continue

            parts = sif_file.replace(".sif", "").split("_")
            dataset = "_".join(parts[1:-1])
            scoring = parts[-1]

            G_pred = utils.load_sif(os.path.join(recon_folder, sif_file))

            shd = metrics.structural_hamming_distance(G_true, G_pred)
            precision, recall, f1 = metrics.edge_scores(G_true, G_pred)

            results.append([network_folder, dataset, scoring, shd,
                            precision, recall, f1])

        results.sort(key=lambda x: x[6], reverse=True)

        csv_file = os.path.join(eval_dir, f"evaluation_{network_folder}.csv")
        with open(csv_file, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["network_id", "dataset", "scoring", "SHD", "precision", "recall", "F1"])
            for row in results:
                writer.writerow([row[0], row[1], row[2], row[3],
                                 f"{row[4]:.3f}", f"{row[5]:.3f}", f"{row[6]:.3f}"])
                
def run_given_models():
    set_seed(333)

    if not os.path.exists(NET_DIR):
        os.makedirs(NET_DIR)
    if not os.path.exists(TRAJ_DIR_SYNC):
        os.makedirs(TRAJ_DIR_SYNC)
    if not os.path.exists(TRAJ_DIR_ASYNC):
        os.makedirs(TRAJ_DIR_ASYNC)

    for model_name in sorted(os.listdir(MODELS_DIR)):
        model_path = os.path.join(MODELS_DIR, model_name)
        if not os.path.isdir(model_path):
            continue

        filename = os.path.join(model_path, "model.txt")
        if not os.path.exists(filename):
            continue

        network_id = os.path.basename(model_path)
        net = utils.convert_model_to_dict(filename)
        utils.save_network_full(net, NET_DIR, network_id)

        num_nodes = len(net)

        stg_sync = network_analysis.get_stg_from_network(net, "synchronous")
        stg_async = network_analysis.get_stg_from_network(net, "asynchronous")

        attractor_sets_sync = network_analysis.get_attractors(stg_sync)
        basins_sync = network_analysis.analyze_entire_state_space(
            stg_sync, 
            attractor_sets_sync, 
            "synchronous"
        )
        stats_sync = network_analysis.stg_statistics(basins_sync, attractor_sets_sync)

        data_sync = datasets.create_datasets_models_sync(stg_sync, stats_sync)
        data_async = datasets.create_datasets_models_async(stg_async)
        utils.generate_files_with_trajectories(data_sync, num_nodes, TRAJ_DIR_SYNC, network_id)
        utils.generate_files_with_trajectories(data_async, num_nodes, TRAJ_DIR_ASYNC, network_id)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Parameter required: 'gen' to generate data, 'eval' to evaluate reconstruction")
        sys.exit(1)

    mode = sys.argv[1].lower()
    if mode == "gen":
        run_generate_data()
    elif mode == "eval":
        run_evaluate_reconstruction(NET_DIR, EVAL_DIR_SYNC, RECON_DIR_SYNC)
        run_evaluate_reconstruction(NET_DIR, EVAL_DIR_ASYNC, RECON_DIR_ASYNC)
    elif mode == "model":
        run_given_models()
    else:
        print(f"Unknown parameter: {mode}")
        print("Use 'gen' to generate data or 'eval' to evaluate reconstruction or 'model' to generate data for given models")
        sys.exit(1)