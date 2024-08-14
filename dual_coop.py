import numpy as np
from scipy.optimize import minimize

# Define problem parameters
W = 5  # Number of workers
U = 3  # Number of users
deadline = 10  # Example value
q = np.random.rand(U, U)  # Example random q matrix
d = np.random.rand(U, W)  # Example random d matrix
agg_delay = np.random.rand(W)  # Example random aggregation delay vector

# Initialize variables
x = np.random.randint(0, 2, size=(U, W))  # Binary variables x
y = np.random.randint(0, 2, size=(W, W))  # Binary variables y
s = np.zeros((U, W))  # Slack variables for node assignment constraint
t = np.zeros((U, W))  # Slack variables for worker utilization constraint
u = np.zeros(W)  # Slack variables for cooperation constraint 1
v = np.zeros((W, W))  # Slack variables for cooperation constraint 2
w = np.zeros(W)  # Slack variables for deadline constraint

# Augmented Lagrangian Function
def augmented_lagrangian(x, y, lambda_, rho):
    obj_value = 0.0
    
    # Original objective function
    for i in range(W):
        for a in range(U):
            for b in range(U):
                if b != a:
                    obj_value += y[i, i] * x[a, i] * x[b, i] * q[a, b]
        for j in range(W):
            if j != i:
                for a in range(U):
                    for b in range(U):
                        obj_value += y[i, j] * x[a, i] * x[b, j] * q[a, b]
    
    # Penalty terms based on Lagrange multipliers and constraints
    node_assignment_constraint = np.sum(x, axis=1) - 1 + np.sum(s, axis=1)
    worker_utilization_constraint = np.sum(x, axis=0) + 4 * (1 - x) + np.sum(t, axis=0) - 2
    
    lagrangian = obj_value
    
    # Adding penalty terms to the Lagrangian
    lagrangian += np.dot(lambda_['node_assignment'], node_assignment_constraint)
    lagrangian += (rho / 2) * np.sum(node_assignment_constraint**2)
    
    lagrangian += np.sum(lambda_['worker_utilization'] * worker_utilization_constraint)
    lagrangian += (rho / 2) * np.sum(worker_utilization_constraint**2)
    
    return -lagrangian  # Minimize negative to maximize

# Primal Variable Updates
def update_x_y(x, y, s, t, lambda_, rho):
    def objective(x_flat_y_flat):
        x_new = x_flat_y_flat[:U*W].reshape((U, W))
        y_new = x_flat_y_flat[U*W:].reshape((W, W))
        
        # Calculate augmented Lagrangian value
        lagrangian_value = augmented_lagrangian(x_new, y_new, lambda_, rho)
        
        return lagrangian_value
    
    def constraint(x_flat_y_flat):
        x_new = x_flat_y_flat[:U*W].reshape((U, W))
        y_new = x_flat_y_flat[U*W:].reshape((W, W))
        
        constraints = []
        
        # Define constraints as residuals
        node_assignment_constraint = np.sum(x_new, axis=1) - 1
        worker_utilization_constraint = np.sum(x_new, axis=0) + 4 * (1 - x_new) - 2
        
        constraints += list(node_assignment_constraint)
        constraints += list(worker_utilization_constraint.flatten())
        
        return constraints
    
    x_flat_y_flat = np.concatenate([x.flatten(), y.flatten()])
    
    # Solve the constrained optimization problem
    res = minimize(objective, x_flat_y_flat, constraints={'type': 'eq', 'fun': constraint}, method='SLSQP')
    x_flat_y_flat_new = res.x
    
    # Extract updated x and y
    x_new = x_flat_y_flat_new[:U*W].reshape((U, W))
    y_new = x_flat_y_flat_new[U*W:].reshape((W, W))

    return x_new, y_new

# Dual Variable Updates
def update_lagrange_multipliers(lambda_, x, s, t, rho):
    node_assignment_residual = np.sum(x, axis=1) - 1 + np.sum(s, axis=1)
    worker_utilization_residual = np.sum(x, axis=0) + 4 * (1 - x) + np.sum(t, axis=0) - 2
    
    lambda_['node_assignment'] += rho * node_assignment_residual
    lambda_['worker_utilization'] += rho * worker_utilization_residual

    return lambda_

# Residual Calculations
def calculate_primal_residual(x, s, t):
    node_assignment_residual = np.sum(x, axis=1) - 1 + np.sum(s, axis=1)
    worker_utilization_residual = np.sum(x, axis=0) + 4 * (1 - x) + np.sum(t, axis=0) - 2
    
    residual = np.linalg.norm(node_assignment_residual)
    residual += np.linalg.norm(worker_utilization_residual)
    
    return residual

def calculate_dual_residual(lambda_, lambda_prev):
    residual = np.linalg.norm(lambda_['node_assignment'] - lambda_prev['node_assignment'])
    residual += np.linalg.norm(lambda_['worker_utilization'] - lambda_prev['worker_utilization'])
    return residual

# Update Slack Variables
def update_slack_variables(x, y, s, t, u, v, w, rho):
    s_new = s + (np.sum(x, axis=1, keepdims=True) - 1)
    t_new = t + (np.sum(x, axis=0) + 4 * (1 - x) - 2)
    u_new = u  # Assuming u is updated elsewhere in your logic
    v_new = v  # Assuming v is updated elsewhere in your logic
    w_new = w  # Assuming w is updated elsewhere in your logic
    
    return s_new, t_new, u_new, v_new, w_new
# ADMM iterations
max_iter = 100
tolerance = 1e-4
rho = 1e-2  # Example step size, adjust as needed

# Initialize lambda as a dictionary of zero vectors of appropriate size
lambda_ = {
    'node_assignment': np.zeros(U),
    'worker_utilization': np.zeros((U, W)),
}

for iter in range(max_iter):
    # Update primal variables x, y
    x, y = update_x_y(x, y, s, t, lambda_, rho)
    
    # Save previous lambda values for dual residual calculation
    if iter > 0:
        lambda_prev = lambda_
    else:
        lambda_prev = {'node_assignment': np.zeros(U), 'worker_utilization': np.zeros((U, W))}
        
    # Update slack variables s, t, u, v, w
    s, t, u, v, w = update_slack_variables(x, y, s, t, u, v, w, rho)
    
    # Update Lagrange multipliers lambda_
    lambda_ = update_lagrange_multipliers(lambda_, x, s, t, rho)
    
    # Calculate residuals
    primal_residual = calculate_primal_residual(x, s, t)
    dual_residual = calculate_dual_residual(lambda_, lambda_prev)
    
    print(f"Iteration {iter}, Primal Residual: {primal_residual}, Dual Residual: {dual_residual}")
    
    # Check convergence criteria
    if primal_residual < tolerance and dual_residual < tolerance:
        break

# Output the final solutions
print("Optimal x:")
print(x)
print("Optimal y:")
print(y)
