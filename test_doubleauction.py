import numpy as np
from docplex.mp.model import Model

# Mock classes for User and Worker
class User:
    def __init__(self, pay, user_id,fov_range):
        self.pay = pay
        self.user_id = user_id
        self.service = type('', (), {'deadline': 8})()  # Mock service with deadline
        self.fov_range = fov_range
        
class Worker:
    def __init__(self, bid, worker_id):
        self.bid = bid
        self.worker_id = worker_id

users_out_of_range = [
    # Cluster 1 (High FoV range 80-100m)
    User(pay=9, user_id=0, fov_range=100),  # Highest payment
    User(pay=8, user_id=1, fov_range=90),
    User(pay=7, user_id=2, fov_range=80),
    
    # Cluster 2 (Medium FoV range 50-70m) 
    User(pay=6, user_id=3, fov_range=70),
    User(pay=5, user_id=4, fov_range=60),
    User(pay=5, user_id=5, fov_range=50),
    
    # Cluster 3 (Low FoV range 20-40m)
    User(pay=4, user_id=6, fov_range=40),
    User(pay=3, user_id=7, fov_range=30),
    User(pay=3, user_id=8, fov_range=20),
    User(pay=4, user_id=9, fov_range=35)
]

# 2. Auto-generate utility matrix based on FoV ranges
def generate_utility(users):
    n = len(users)
    utility = np.zeros((n, n))
    
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            # Higher utility when both have good FoV ranges
            utility[i][j] = 0.1 + 0.9 * min(users[i].fov_range, users[j].fov_range)/100
    
    # Enhance intra-cluster utilities
    clusters = [[0,1,2], [3,4,5], [6,7,8,9]]
    for cluster in clusters:
        for i in cluster:
            for j in cluster:
                if i != j:
                    utility[i][j] *= 1.5  # Boost intra-cluster links
                    
    np.fill_diagonal(utility, 0)
    return utility

utility_matrix = generate_utility(users_out_of_range)


workers = [
    # Specialists (lower base bid but optimized for their cluster)
    Worker(bid=1, worker_id=0),  # Cluster 1 specialist
    Worker(bid=3, worker_id=1),  # Cluster 2 specialist  
    Worker(bid=2, worker_id=2),  # Cluster 3 specialist
    
    # Generalists (higher bid but better overall performance)
    Worker(bid=4, worker_id=3),  # Performance generalist
    Worker(bid=6, worker_id=4)   # Premium generalist
]

# 2. Delay Matrix reflecting CPU capabilities
def generate_delay_matrix(users, workers):
    """Delay inversely proportional to worker bid, with cluster optimization"""
    delays = np.zeros((len(users), len(workers)))
    
    for i, user in enumerate(users):
        for j, worker in enumerate(workers):
            # Base delay inversely proportional to bid
            base_delay = 6 - worker.bid  # Bid 1→5 delay, Bid 6→0 delay
                        
    return delays

total_delay = generate_delay_matrix(users_out_of_range, workers)


def test_optimization_problem():
    # Test data setup
    num_users = 10
    num_workers = 5
        
    # Next delay matrix (same shape as total_delay for this test)
    next_delay_matrix = total_delay.copy()
    
    # Parameters
    dec_percentage = 0.1
    sim = None  # Not used in current implementation
    
    # Run the optimization
    selected_workers, objective_value, user_sat, worker_sat = optimization_problem(
        users_out_of_range, workers, total_delay, next_delay_matrix, dec_percentage, sim
    )
    
    # Print results
    print("\nTest Results:")
    print("Selected workers:", selected_workers)
    print("Objective value:", objective_value)
    print("User satisfaction:", user_sat)
    print("Worker satisfaction:", worker_sat)
    
    # Basic assertions
    assert len(selected_workers) == len(users_out_of_range)
    assert isinstance(objective_value, float)
    assert 0 <= user_sat <= 1
    assert isinstance(worker_sat, float)

def simplified_calculate_satisfaction_ratios(users, workers, x, evaluation=False):
    """Simplified version with utility matrix and basic cost calculation"""
    
    max_possible_cost = max(w.bid for w in workers)
    max_possible_payment = sum(u.pay for u in users)
    
    # User satisfaction calculation using utility matrix
    user_satisfaction = 0.0
    positive_sat = 0
    
    for i, u in enumerate(users):
        max_shared_interest_i = sum(
            utility_matrix[i][k]
            for k in range(len(users)) if i != k
        )
        # Actual shared interest
        shared_interest_i = sum(
            x[i, j] * x[k, j] * utility_matrix[i][k]
            for j in range(len(workers))
            for k in range(len(users)) if i != k
        )
        NSI_i = shared_interest_i / max_shared_interest_i if max_shared_interest_i > 0 else 0

        # Normalized cost
        cost = sum(x[i, j] * workers[j].bid for j in range(len(workers)))
        norm_cost = cost / max_possible_cost if max_possible_cost > 0 else 0
        
        # Simple satisfaction: shared interest - normalized cost
        user_sat_i = NSI_i - norm_cost
        
        if evaluation and user_sat_i > 0:
            positive_sat += 1
        user_satisfaction += user_sat_i
    
    if evaluation:
        user_satisfaction = positive_sat / len(users)
    
    # Linear worker satisfaction calculation
    worker_satisfaction = 0.0
    worker_satisfaction_list = []
    max_worker_bid = max(w.bid for w in workers) if workers else 1
    max_user_payment = max(u.pay for u in users) if users else 1
    
    for j, w in enumerate(workers):
        # Linear terms only
        payment = sum(x[i, j] * users[i].pay for i in range(len(users)))
        cost = sum(x[i, j] * w.bid for i in range(len(users)))
        
        # Linear satisfaction metric (payment - cost) normalized by max possible
        worker_sat_j = (payment - cost) / (max_user_payment + max_worker_bid)
        
        worker_satisfaction += worker_sat_j
        worker_satisfaction_list.append(worker_sat_j)
    
    # Normalize by number of workers if needed
    if len(workers) > 0:
        worker_satisfaction /= len(workers)

    return user_satisfaction, worker_satisfaction, worker_satisfaction_list

# Replace the original function with simplified version for testing
calculate_satisfaction_ratios = simplified_calculate_satisfaction_ratios


def optimization_problem(users_out_of_range, workers, total_delay, next_delay_matrix, dec_percentage, sim):
    assignmnet_model = Model('DoubleAuctionAssignment')

    users_shape = total_delay.shape[0]
    workers_shape = total_delay.shape[1]

    x = assignmnet_model.binary_var_matrix(users_shape, workers_shape, name="x")

    result = np.full(shape=(users_shape, workers_shape), fill_value=-1)
    selected_workers = np.full(shape=(users_shape), fill_value=-1)
    selected_workers = selected_workers.astype(int)

    # Constraints: Service at one node
    assignmnet_model.add_constraints(
        (assignmnet_model.sum(x[i, j] for j in range(workers_shape)) <= 1 for i in range(users_shape)),
        names='service_at_one_node')

    # Constraints: Perception constraint
    for i, user in enumerate(users_out_of_range):
        for j, worker in enumerate(workers):
            sum_of_users_at_worker = assignmnet_model.sum(x[i_prime, j] for i_prime in range(users_shape))
            assignmnet_model.add_constraint(sum_of_users_at_worker + (1 - x[i, j]) * 4 >= 2)

    # Constraints: Deadline
    for j, worker in enumerate(workers):
        assignmnet_model.add_constraint(
            assignmnet_model.sum(next_delay_matrix[i, j] * x[i, j] for i, user in enumerate(users_out_of_range)) <= users_out_of_range[0].service.deadline,
            ctname='deadline')
    # Objective: Maximize combined satisfactions
    user_sat,worker_sat, worker_sat_list = calculate_satisfaction_ratios(users_out_of_range, workers, x)
    #for j in range(len(workers)):
    #    assignmnet_model.add_constraint(worker_sat_list[j] >= 0)

    assignmnet_model.set_objective('max',user_sat+ worker_sat)
    #obj_fn = sum(sum([x[ia,j]*x[ib,j]*utility_matrix[ia][ib] for ib in range(users_shape) if ia!=ib  ]) for ia in range(users_shape)  for j in range(workers_shape))
    #assignmnet_model.set_objective('max',obj_fn)

    solution = assignmnet_model.solve()
    
    print(solution)
    for i in range(users_shape):
        for j in range(workers_shape):
            result[i][j] = x[(i, j)].solution_value

    user_sat, worker_sat, _ = calculate_satisfaction_ratios(users_out_of_range, workers, result,evaluation=True)

    for i in range(users_shape):
        try:
            selected_workers[i] = np.where(result[i] == 1)[0][0]
        except:  # if not found
            selected_workers[i] = -1

    return selected_workers, solution.objective_value, user_sat, worker_sat



if __name__ == "__main__":
    test_optimization_problem()