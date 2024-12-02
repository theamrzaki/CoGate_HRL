# Function to maximize worker cooperation with agg_delay constraint
def worker_cooperation_with_constraint(workers, user_assignments, max_agg_delay=0.1):
    clusters = []
    used_workers = set()  # Track workers that are already part of a cluster

    for i in range(len(workers)):
        if i not in used_workers:
            current_cluster = []
            current_worker_users = user_assignments[i]

            # Only include non-empty workers
            if current_worker_users:
                current_cluster.append(i)
                used_workers.add(i)

                # Initialize the aggregated delay for this cluster
                agg_delay_cluster = get_agg_delay(workers[i])

                # Try to add more workers to this cluster while respecting the agg_delay constraint
                for j in range(i + 1, len(workers)):
                    if j not in used_workers and user_assignments[j]:  # Skip empty workers
                        worker_agg_delay = get_agg_delay(workers[j])

                        # Calculate the new aggregated delay if this worker is added
                        new_agg_delay = agg_delay_cluster + worker_agg_delay

                        # Check if the new aggregated delay respects the constraint
                        if new_agg_delay <= max_agg_delay:
                            current_cluster.append(j)
                            used_workers.add(j)
                            agg_delay_cluster = new_agg_delay  # Update the cluster's aggregated delay

            # If no peers were added, include the current worker alone
            if not current_cluster:
                current_cluster.append(i)

            # Add this cluster to the list of clusters, repeating it for each worker in the cluster
            for worker_id in current_cluster:
                clusters.append(current_cluster)

    return clusters
