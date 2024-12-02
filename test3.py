
# Function to maximize worker cooperation while minimizing cluster latency
def worker_cooperation(workers, user_assignments, deadline):
    clusters = []
    used_workers = set()  # Track workers that are already part of a cluster
    cooperation_delay = 1e8  # The base delay for cooperation

    for i in range(len(workers)):
        if i not in used_workers:
            current_cluster = []
            current_worker_users = user_assignments[i]

            # Only include non-empty workers
            if current_worker_users:
                current_cluster.append(i)
                used_workers.add(i)

                # Initialize cluster latency as the latency of the first worker
                current_cluster_latency = get_worker_latency(workers[i])

                # Try to add more workers to this cluster while respecting the latency constraint
                for j in range(i + 1, len(workers)):
                    if j not in used_workers and user_assignments[j]:  # Skip empty workers
                        worker_latency = get_worker_latency(workers[j])
                        
                        # Calculate the new cluster delay based on the size of the cluster
                        cluster_size = len(current_cluster) + 1
                        # Select the cluster head (worker with the largest CPU)
                        cluster_head_idx = max(current_cluster, key=lambda w: workers[w].cpuFreq)
                        cluster_head_cpu = workers[cluster_head_idx].cpuFreq

                        # Divide the cooperation delay by the cluster head's CPU capacity
                        cluster_delay = cooperation_delay * (cluster_size) / converters.Ghz_cyclepersec(cluster_head_cpu)

                        # Check if adding this worker respects the deadline
                        new_cluster_latency = max(current_cluster_latency, worker_latency)
                        if new_cluster_latency + cluster_delay <= deadline:
                            current_cluster.append(j)
                            used_workers.add(j)
                            current_cluster_latency = new_cluster_latency

            # If no peers were added, include the current worker alone
            if not current_cluster:
                current_cluster.append(i)

            # Add this cluster to the list of clusters, repeating it for each worker in the cluster
            for worker_id in current_cluster:
                clusters.append(current_cluster)

    return clusters

