import numpy as np
import matplotlib.pyplot as plt
import time

# Global constants and defaults
QUIET = False
MAX_ITER = 1000
ABSTOL = 1e-4
RELTOL = 1e-2
#lis 7 
#read 8
#10
#10
def admm_knapsack(weights, values, capacities, rho=1.0, alpha=1.0):
    n = len(weights)
    m = len(capacities)
    
    # Initialize variables
    x = np.zeros((m, n))  # items in knapsacks
    z = np.zeros((m, n))  # auxiliary variable
    u = np.zeros((m, n))  # scaled dual variables
    
    def objective(x):
        return np.sum(values * x)
    
    def projection_knapsack(y, weights, capacities):
        x_proj = np.zeros_like(y) 
        remaining_capacities = capacities.copy()
        
        # Sort items by value-to-weight ratio
        indices = np.argsort(-values / weights)
        
        for j in indices:
            for i in range(m):
                if weights[j] <= remaining_capacities[i] and np.sum(x_proj[:, j]) == 0:
                    x_proj[i, j] = 1
                    remaining_capacities[i] -= weights[j]
                    break
        return x_proj
    
    if not QUIET:
        print(f"{'iter':>3s}\t{'r norm':>10s}\t{'eps pri':>10s}\t{'s norm':>10s}\t{'eps dual':>10s}\t{'objective':>10s}")
    
    history = {'objval': [], 'r_norm': [], 's_norm': [], 'eps_pri': [], 'eps_dual': []}
    
    start_time = time.time()
    for k in range(MAX_ITER):
        # x-update
        x = projection_knapsack(z - u, weights, capacities)
        
        # z-update with relaxation
        zold = z.copy()
        x_hat = alpha * x + (1 - alpha) * zold
        z = np.clip(x_hat + u, 0, 1)
        
        # u-update
        u = u + (x_hat - z)
        
        # Diagnostics, reporting, termination checks
        obj_val = objective(x)
        r_norm = np.linalg.norm(x - z)
        s_norm = np.linalg.norm(-rho * (z - zold))
        eps_pri = np.sqrt(m * n) * ABSTOL + RELTOL * max(np.linalg.norm(x), np.linalg.norm(-z))
        eps_dual = np.sqrt(m * n) * ABSTOL + RELTOL * np.linalg.norm(rho * u)
        
        history['objval'].append(obj_val)
        history['r_norm'].append(r_norm)
        history['s_norm'].append(s_norm)
        history['eps_pri'].append(eps_pri)
        history['eps_dual'].append(eps_dual)
        
        if not QUIET:
            print(f"{k+1:3d}\t{r_norm:10.4f}\t{eps_pri:10.4f}\t{s_norm:10.4f}\t{eps_dual:10.4f}\t{obj_val:10.2f}")
        
        if r_norm < eps_pri and s_norm < eps_dual:
            break
    
    if not QUIET:
        elapsed_time = time.time() - start_time
        print(f"Elapsed time is {elapsed_time:.6f} seconds.")
    
    return x, obj_val, history

# Example problem data
np.random.seed(0)
n = 10
m = 6
weights = np.random.randint(1, 60, size=n)
values = np.random.randint(1, 100, size=n)
capacities = np.random.randint(20, 50, size=m)

# Solve problem
x, obj_val, history = admm_knapsack(weights, values, capacities, rho=1.0, alpha=1.0)

# Reporting
K = len(history['objval'])

print("Final x matrix (items in knapsacks):")
print(x)
print("Objective value:", obj_val)

plt.figure()
plt.plot(range(1, K + 1), history['objval'], 'k', markersize=10, linewidth=2)
plt.ylabel('Objective value')
plt.xlabel('Iteration')
plt.title('Convergence of Objective Value')
plt.grid(True)
plt.show()

plt.figure()
plt.subplot(2, 1, 1)
plt.semilogy(range(1, K + 1), np.maximum(1e-8, history['r_norm']), 'k', linewidth=2, label='||r||_2')
plt.semilogy(range(1, K + 1), history['eps_pri'], 'k--', linewidth=2, label='eps_pri')
plt.ylabel('||r||_2')
plt.legend()

plt.subplot(2, 1, 2)
plt.semilogy(range(1, K + 1), np.maximum(1e-8, history['s_norm']), 'k', linewidth=2, label='||s||_2')
plt.semilogy(range(1, K + 1), history['eps_dual'], 'k--', linewidth=2, label='eps_dual')
plt.ylabel('||s||_2')
plt.xlabel('Iteration')
plt.legend()

plt.grid(True)
plt.show()
