import random

def trajectory_len(max_transient, attractor_size, n_cycles):
    return max_transient + n_cycles * attractor_size + 1 

def simulate_trajectory(stg, start_state, n_steps, asynchronous=False):
    trajectory = [start_state]
    current_state = start_state
    
    for _ in range(n_steps - 1):
        successors = list(stg.successors(current_state))
        if not successors:
            trajectory.append(current_state)
        else:
            if asynchronous:
                current_state = random.choice(successors)
            else:
                current_state = successors[0]
            trajectory.append(current_state)
    
    return trajectory

def sample_trajs(traj_list, step):
    return [traj[::step] for traj in traj_list]

def create_trajectory_start_state(stg, start_state, traj_len, asynchronous=False):
    traj = simulate_trajectory(
        stg,
        start_state,
        n_steps=traj_len,
        asynchronous=asynchronous,
    )

    return traj

def create_dataset_all_max_transient(
    stg,
    stg_stats,
    n_cycles=0,
    asynchronous=False
):
    trajectories = []

    max_transients = stg_stats["max_transient_len_per_attractor"]
    attractor_sizes = stg_stats["attractor_sizes"]
    start_states = stg_stats["longest_path_states_start"]

    for aid, states in start_states.items():
        traj_len = trajectory_len(
            max_transients[aid],
            attractor_sizes[aid],
            n_cycles
        )

        for start in states:
            trajectories.append(
                create_trajectory_start_state(
                    stg,
                    start,
                    traj_len,
                    asynchronous
                )
            )

    return trajectories

def create_dataset_attractors_only(
    stg,
    stg_stats,
    n_cycles=1,
    asynchronous=False
):
    trajectories = []

    representative_nodes = stg_stats["representative_attractor_state"]
    attractor_sizes = stg_stats["attractor_sizes"]

    for aid, node in representative_nodes.items():
        traj_len = trajectory_len(
            0,
            attractor_sizes[aid],
            n_cycles
        )

        trajectories.append(
            create_trajectory_start_state(
                stg,
                node,
                traj_len,
                asynchronous
            )
        )

    return trajectories


def create_datasets_sync(
    stg,
    stg_stats,
    step_sizes=[1, 3, 5]
):
    datasets = {}

    trajectories_first_node = create_dataset_all_max_transient(
        stg, stg_stats, n_cycles=0, asynchronous=False
    )

    trajectories_one_cycle = create_dataset_all_max_transient(
        stg, stg_stats, n_cycles=1, asynchronous=False
    )

    trajectories_three_cycles = create_dataset_all_max_transient(
        stg, stg_stats, n_cycles=3, asynchronous=False
    )

    trajectories_attractors_1 = create_dataset_attractors_only(
        stg, stg_stats, n_cycles=1, asynchronous=False
    )

    trajectories_attractors_3 = create_dataset_attractors_only(
        stg, stg_stats, n_cycles=3, asynchronous=False
    )

    for step in step_sizes:
        datasets[f"all_max_transient_0cycles_step{step}"] = \
            sample_trajs(trajectories_first_node, step)

        datasets[f"all_max_transient_1cycle_step{step}"] = \
            sample_trajs(trajectories_one_cycle, step)

        datasets[f"all_max_transient_3cycles_step{step}"] = \
            sample_trajs(trajectories_three_cycles, step)

        datasets[f"all_attractors_1cycle_step{step}"] = \
            sample_trajs(trajectories_attractors_1, step)

        datasets[f"all_attractors_3cycles_step{step}"] = \
            sample_trajs(trajectories_attractors_3, step)

    return datasets

def create_datasets_async(
    stg, 
    num_of_trajectories=[1, 5, 10, 30],
    trajectories_len=[5, 10, 20, 50, 100],
    step_sizes=[1, 3, 5]
):
    nodes = list(stg.nodes())
    datasets = {}

    for n_traj in num_of_trajectories:
        for traj_len in trajectories_len:
            trajectories = []
            for _ in range(n_traj):
                start_state = random.choice(nodes)
                traj = simulate_trajectory(stg, start_state, traj_len, asynchronous=True)
                trajectories.append(traj)

            for step in step_sizes:
                key = f"Trajectories{n_traj}_of_len{traj_len}_step{step}"
                datasets[key] = sample_trajs(trajectories, step)

    return datasets


def create_datasets_models_sync(
    stg,
    stg_stats,
    step_sizes = [1]
):
    datasets = {}

    trajectories_one_cycle = create_dataset_all_max_transient(
        stg, stg_stats, n_cycles=1, asynchronous=False
    )

    for step in step_sizes:
        datasets[f"all_max_transient_1cycle_step{step}"] = \
            sample_trajs(trajectories_one_cycle, step)
        
    return datasets
    
def create_datasets_models_async(
    stg, 
    num_of_trajectories=[30],
    trajectories_len=[20, 50, 100],
    step_sizes=[1, 3]
):
    nodes = list(stg.nodes())
    datasets = {}

    for n_traj in num_of_trajectories:
        for traj_len in trajectories_len:
            trajectories = []
            for _ in range(n_traj):
                start_state = random.choice(nodes)
                traj = simulate_trajectory(stg, start_state, traj_len, asynchronous=True)
                trajectories.append(traj)

            for step in step_sizes:
                key = f"Trajectories{n_traj}_of_len{traj_len}_step{step}"
                datasets[key] = sample_trajs(trajectories, step)

    return datasets
