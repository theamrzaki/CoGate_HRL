import numpy as np
from scipy.optimize import minimize

# Define problem parameters
W = 5  # Number of workers
U = 1  # Number of users
deadline = 100  # Example value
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

def augmented_lagrangian(x, y, lambda_, rho):
    obj_value = 0.0
    
    # Original objective function
    # Modify based on your specific problem's objective
    obj_value += original_objective(x, y)
    
    # Penalty terms based on Lagrange multipliers and constraints
    # Modify based on your specific problem's constraints
    penalty_terms = 0.0
    penalty_terms += np.sum(lambda_ * constraint_residuals(x, y))
    
    # Augmented Lagrangian function
    lagrangian_value = obj_value + (rho / 2) * np.linalg.norm(constraint_residuals(x, y))**2 + penalty_terms
    
    return -lagrangian_value  # Minimize negative to maximize

def original_objective(x, y):    
    # Calculate objective function value
    obj_value = 0.0

    # Calculate the objective function value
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
    
    return -obj_value

def constraint_residuals(x,y):
    constraints = []

    # Node assignment constraint
    for a in range(U):
        constraints.append(np.sum(x[a, :]) - 1 + np.sum(s[a, :]))
    
    # Worker utilization constraint
    for i in range(W):
        for a in range(U):
            constraints.append(np.sum(x[:, i]) + (1 - x[a, i]) * 2 * 2 - 2 + np.sum(t[a, i]))

    # Cooperation constraint 1
    #for i in range(W):
    #    constraints.append(np.sum(x_new[:, i]) - y_new[i, i] + u[i])

    # Cooperation constraint 2
    #for i in range(W):
    #    for j in range(W):
    #        if i != j:
    #            constraints.append(np.sum(x_new[:, j]) - y_new[i, j] + v[i, j])

    # Deadline constraint
    #for j in range(W):
    #    constraints.append(np.sum(d[:, j] * x_new[:, j]) + np.sum(y_new[j, :] * agg_delay) - deadline + w[j])

    return constraints    # Initial guess for variables (flatten x and y into a single vector)


# Define functions for ADMM updates
def update_x_y(x, y, s, t, u, v, w, lambda_, rho):
    # Objective function to maximize
    def objective(x_flat_y_flat):
        x_new = x_flat_y_flat[:U*W].reshape((U, W))
        y_new = x_flat_y_flat[U*W:].reshape((W, W))
        
        # Calculate augmented Lagrangian value
        lagrangian_value = augmented_lagrangian(x_new, y_new, lambda_, rho)
        
        return lagrangian_value# -obj_value  # Minimize negative to maximize

    # Constraints for minimize function
    def constraint(x_flat_y_flat):
        x_new = x_flat_y_flat[:U*W].reshape((U, W))
        y_new = x_flat_y_flat[U*W:].reshape((W, W))
        
        constraints = []
        # Define constraints as residuals with respect to Lagrange multipliers
        constraints += constraint_residuals(x_new, y_new)
        
        return constraints
    
    x_flat_y_flat = np.concatenate([x.flatten(), y.flatten()])

    # Solve the constrained optimization problem
    res = minimize(objective, x_flat_y_flat, constraints={'type': 'eq', 'fun': constraint})
    x_flat_y_flat_new = res.x

    # Extract updated x and y
    x_new = x_flat_y_flat_new[:U*W].reshape((U, W))
    y_new = x_flat_y_flat_new[U*W:].reshape((W, W))

    return x_new, y_new

def update_s_t_u_v_w(x, y, s, t, u, v, w):
    # Update slack variables s, t, u, v, w
    s_new = np.zeros_like(s)
    t_new = np.zeros_like(t)
    u_new = np.zeros_like(u)
    v_new = np.zeros_like(v)
    w_new = np.zeros_like(w)

    # Node assignment constraint residuals
    for a in range(U):
        s_new[a, :] = s[a, :] + np.sum(x[a, :]) - 1

    # Worker utilization constraint residuals
    for i in range(W):
        for a in range(U):
            t_new[a, i] = t[a, i] + np.sum(x[:, i]) + (1 - x[a, i]) * 2 * 2 - 2

    # Cooperation constraint 1 residuals
    #for i in range(W):
    #    u_new[i] = u[i] + np.sum(x[:, i]) - y[i, i]

    # Cooperation constraint 2 residuals
    #for i in range(W):
    #    for j in range(W):
    #        if i != j:
    #            v_new[i, j] = v[i, j] + np.sum(x[:, j]) - y[i, j]

    # Deadline constraint residuals
    #for j in range(W):
    #    w_new[j] = w[j] + np.sum(d[:, j] * x[:, j]) + np.sum(y[j, :] * agg_delay) - deadline

    return s_new, t_new, u_new, v_new, w_new


def calculate_primal_residual(x, y, s, t, u, v, w):
    # Calculate primal residual
    residual = 0.0
    
    # Node assignment constraint residuals
    for a in range(U):
        residual += np.sum(x[a, :]) - 1 + np.sum(s[a, :])
    
    # Worker utilization constraint residuals
    for i in range(W):
        for a in range(U):
            residual += np.sum(x[:, i]) + (1 - x[a, i]) * 2 * 2 - 2 + np.sum(t[a, i])
    
    # Cooperation constraint 1 residuals
    #for i in range(W):
    #    residual += np.sum(x[:, i]) - y[i, i] + u[i]
    
    # Cooperation constraint 2 residuals
    #for i in range(W):
    #    for j in range(W):
    #        if i != j:
    #            residual += np.sum(x[:, j]) - y[i, j] + v[i, j]
    
    # Deadline constraint residuals
    #for j in range(W):
    #    residual += np.sum(d[:, j] * x[:, j]) + np.sum(y[j, :] * agg_delay) - deadline + w[j]
    
    return residual

def calculate_dual_residual(lambda_, lambda_prev):
    # Calculate dual residual
    residual = np.linalg.norm(lambda_ - lambda_prev)
    return residual

def update_lagrange_multipliers(lambda_, lambda_prev, x, y, s, t, u, v, w):
    # Update Lagrange multipliers lambda_

    # Calculate primal and dual residuals
    primal_residual = calculate_primal_residual(x, y, s, t, u, v, w)
    dual_residual = calculate_dual_residual(lambda_, lambda_prev)

    # Update rule based on ADMM specifics (adjust as needed)
    lambda_new = lambda_ + rho * (primal_residual + dual_residual)

    return lambda_new


# ADMM iterations
max_iter = 100
tolerance = 1e-4
rho = 1e-4  # Example step size, adjust as needed

# Calculate total number of dual variables based on problem constraints
total_dual_variables = 6#U * W + U * W + W + W * (W - 1) + W

# Initialize lambda as a zero vector of appropriate size
lambda_ = np.zeros(total_dual_variables)
for iter in range(max_iter):
    # Update primal variables x, y
    x, y = update_x_y(x, y, s, t, u, v, w, lambda_, rho)

    # Update dual variables s, t, u, v, w
    s, t, u, v, w = update_s_t_u_v_w(x, y, s, t, u, v, w)

    # Update Lagrange multipliers lambda_
    if iter > 0:
        lambda_prev = lambda_
    else:
        lambda_prev = np.zeros(total_dual_variables)

    lambda_ = update_lagrange_multipliers(lambda_, lambda_prev, x, y, s, t, u, v, w)

    # Calculate individual components
    node_assignment_constraint = np.sum(x, axis=1) - 1 + np.sum(s, axis=1)
    worker_utilization_constraint = np.sum(x, axis=0) + 4 * (1 - x) + np.sum(t, axis=0) - 2
    cooperation_constraint_1 = np.diag(np.sum(x, axis=0) - np.diag(y) + u)
    cooperation_constraint_2 = np.sum(x, axis=0) - y + np.sum(v, axis=0)
    deadline_constraint = np.sum(np.dot(d, x.T)) + np.sum(np.dot(y, agg_delay)) + np.sum(w) - deadline

    # Concatenate components and calculate norm
    primal_residual = np.linalg.norm(np.concatenate([
        node_assignment_constraint.reshape(-1),          # Reshape to ensure 1-dimensional
        worker_utilization_constraint.flatten(),         # Flatten to ensure 1-dimensional
        #cooperation_constraint_1.flatten(),              # Flatten to ensure 1-dimensional
        #cooperation_constraint_2.flatten()#,              # Flatten to ensure 1-dimensional
        #np.array([deadline_constraint])                  # Wrap deadline_constraint in np.array to ensure it's 1-dimensional
    ]))

    dual_residual = np.linalg.norm(lambda_ - lambda_prev)  # Dual residual
    #print("x:",x," y:",y)
    print("primal_residual:",primal_residual," dual_residual:",dual_residual)
    #print("------------------")
    # Check convergence criteria
    if primal_residual < tolerance and dual_residual < tolerance:
        break

# Output the final solutions
print("Optimal x:")
print(x)
print("Optimal y:")
print(y)
