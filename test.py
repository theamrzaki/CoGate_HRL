from docplex.mp.model import Model

# Example data
selected_peers = [[0, 1, 2, 3], [0, 2, 3], [0, 1, 3], [0, 1, 2, 3]]

# Create model
assignmnet_model = Model()

# Define workers based on selected_peers
workers = range(len(selected_peers))

# Define variables
y = {(i, j): assignmnet_model.binary_var(name=f"y_{i}_{j}") for i in workers for j in workers if i != j}

# Symmetry in cooperation
for i in range(len(workers)):
    for j in range(i + 1, len(workers)):
        assignmnet_model.add_constraint(y[i, j] == y[j, i])

# Propagated cooperation
for i in range(len(workers)):
    for j in range(len(workers)):
        if i != j:
            for k in range(len(workers)):
                if j != k and i != k:
                    assignmnet_model.add_constraint(y[i, j] + y[j, k] <= 1 + y[i, k])

# Solve the model
assignmnet_model.solve()

# Print solution
print("Solution:")
for i in workers:
    for j in workers:
        if i != j:
            print(f"y[{i},{j}] = {y[i, j].solution_value}")
