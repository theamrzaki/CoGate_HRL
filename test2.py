import numpy as np
import time
from docplex.mp.model import Model
import numpy as np
import time

# Parameters
n = 15  # Number of users
m = 5   # Number of workers
rho = 0.001
max_iter = 5
tolerance = 1e-1

# Sample utility function q
q = np.random.rand(n, n)

# Initialize variables
x = np.random.randint(0, 2, size=(n, m))
y = np.random.randint(0, 2, size=(m, m))
z = np.random.rand(m, m)
lambda_ = np.random.rand(m, m)

# Projection functions to ensure x and y are binary
def project_binary(mat):
    return np.round(mat).astype(int)

# ADMM iterations
def admm_optimization(q, x, y, z, lambda_, rho, max_iter, tolerance):
    m, n = x.shape[1], x.shape[0]
    for iter in range(max_iter):
        x_old = x.copy()
        y_old = y.copy()
        term1_x = np.zeros((n, m))
        term2_x = np.zeros((n, m))
        term_y = np.zeros((m, m))
        term_z = np.zeros((m, m))

        # Precompute terms
        for i in range(m):
            for j in range(m):
                for a in range(n):
                    term1_x[a, i] = sum(x[b, i] * q[a, b] for b in range(n) if b != a)
                    term2_x[a, j] = sum(x[c, j] * q[a, c] for c in range(n) if c != a)
                    term_y[i, j] += x[a, i] * term1_x[a, i] + x[a, j] * term2_x[a, j]

        # Update x
        for a in range(n):
            for i in range(m):
                x[a, i] = 1 if term1_x[a, i] + term2_x[a, i] > 0 else 0

        x = project_binary(x)

        # Apply constraint
        x = add_at_least_two_users_constraint(x)

        # Update y
        for i in range(m):
            for j in range(m):
                y[i, j] = z[i, j] / rho + lambda_[i, j] / rho
                y[i, j] = 1 if y[i, j] > 0.5 else 0

        y = project_binary(y)

        # Update z
        for i in range(m):
            for j in range(m):
                z[i, j] = y[i, j] * term_y[i, j] + lambda_[i, j]

        # Update lambda
        for i in range(m):
            for j in range(m):
                lambda_[i, j] += rho * (z[i, j] - y[i, j] * term_y[i, j])

        # Check convergence
        if np.linalg.norm(x - x_old) < tolerance and np.linalg.norm(y - y_old) < tolerance:
            print(f"Converged in {iter} iterations.")
            break
    else:
        print(f"Reached maximum iterations.")

    return x, y

# Compute the optimal value for the ADMM solution
def compute_optimal_value(x, y, q):
    optimal_value = 0
    for a in range(n):
        for i in range(m):
            for j in range(m):
                term1 = sum(x[a, i] * x[b, i] * q[a, b] for b in range(n) if b != a)
                term2 = sum(x[a, i] * x[c, j] * q[a, c] for c in range(n) if c != a)
                optimal_value += y[i, j] * (term1 + term2)
    return optimal_value

# Add the constraint that at least two users share a worker
def add_at_least_two_users_constraint(x):
    for i in range(x.shape[1]):
        num_assigned_users = np.sum(x[:, i])
        if num_assigned_users < 2:
            least_assigned_user = np.argmin(x[:, i])
            x[least_assigned_user, i] = 1
    return x

# ADMM optimization
start_time = time.time()
x_admm, y_admm = admm_optimization(q, x, y, z, lambda_, rho, max_iter, tolerance)
end_time = time.time()
admm_solve_time = end_time - start_time

admm_optimal_value = compute_optimal_value(x_admm, y_admm, q)

print(f"ADMM Objective Value: {admm_optimal_value}")
print(f"ADMM Solve Time: {admm_solve_time} seconds")




def solve_with_docplex(q, n, m):
    # Create a DOcplex model instance
    model = Model(name="User to Worker Assignment")

    # Decision variables
    x = model.binary_var_matrix(n, m, name="x")
    y = model.binary_var_matrix(m, m, name="y")

    # Objective function
    obj_terms = []
    for a in range(n):
        for i in range(m):
            for j in range(m):
                term1 = sum(x[a, k] * q[a, b] for k in range(m) for b in range(n) if b != a)
                term2 = sum(x[a, k] * q[a, c] for k in range(m) for c in range(n) if c != a)
                obj_terms.append(y[i, j] * (term1 + term2))

    model.maximize(model.sum(obj_terms))

    # Constraints - Ensure each user is assigned to exactly one worker
    for a in range(n):
        model.add_constraint(model.sum(x[a, i] for i in range(m)) == 1, f"user_{a}_assignment")

    # Constraint - At least two users share a worker
    for i in range(m):
        model.add_constraint(model.sum(x[a, i] for a in range(n)) >= 2, f"at_least_two_users_{i}")

    # Solve the problem
    start_time = time.time()
    solution = model.solve(log_output=True)
    end_time = time.time()

    # Check if the solution is feasible
    if solution is None:
        model.report()
        raise ValueError("No feasible solution found.")

    # Get the results
    x_sol = np.array([[x[a, i].solution_value for i in range(m)] for a in range(n)])
    y_sol = np.array([[y[i, j].solution_value for j in range(m)] for i in range(m)])
    obj_value = model.objective_value
    solve_time = end_time - start_time

    return x_sol, y_sol, obj_value, solve_time

# Solve the problem using DOcplex
try:
    x_sol, y_sol, obj_value, solve_time = solve_with_docplex(q, n, m)

    print(f"DOcplex Objective Value: {obj_value}")
    print(f"DOcplex Solve Time: {solve_time} seconds")

    optimality_gap = (obj_value - admm_optimal_value) / obj_value * 100
    print(f"Optimality Gap: {optimality_gap:.2f}%")

except ValueError as e:
    print(e)
