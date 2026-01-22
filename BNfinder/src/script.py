import os
import subprocess

INPUT_DIR_SYNC = "../../BNet/data/trajectories/sync"
RECON_DIR_SYNC = "../data/reconstructions/sync"

INPUT_DIR_ASYNC = "../../BNet/data/trajectories/async"
RECON_DIR_ASYNC = "../data/reconstructions/async"

def run_bnfinder_full_analysis(input_dir, output_dir):
    scoring_methods = ["BDE", "MDL"]

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for item in os.listdir(input_dir):
        network_input_folder = os.path.join(input_dir, item)
        
        if os.path.isdir(network_input_folder) and item.startswith("network_"):
            network_output_folder = os.path.join(output_dir, item)
            if not os.path.exists(network_output_folder):
                os.makedirs(network_output_folder)
            
            bnf_files = [f for f in os.listdir(network_input_folder) if f.endswith('.bnf')]
            
            for bnf_file in bnf_files:
                base_name = os.path.splitext(bnf_file)[0]
                input_path = os.path.join(network_input_folder, bnf_file)

                for method in scoring_methods:
                    out_sif = os.path.join(network_output_folder, base_name + "_" + method + ".sif")

                    if os.path.exists(out_sif):
                        continue

                    command = [
                        "bnf",
                        "-e", input_path,
                        "-n", out_sif,
                        "-s", method,
                        "-l", "3", 
                        "-g"
                    ]
                    
                    try:
                        subprocess.check_call(command)
                    except Exception as e:
                        pass

if __name__ == "__main__":
    run_bnfinder_full_analysis(INPUT_DIR_SYNC, RECON_DIR_SYNC)
    run_bnfinder_full_analysis(INPUT_DIR_ASYNC, RECON_DIR_ASYNC)